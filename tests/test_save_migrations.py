"""Storage codec and backup safeguards without Pygame."""

import json

import pytest

from simple_tower_defense.core import save_migrations as codec
from simple_tower_defense.core import save_store


def legacy(data):
    return json.dumps({**data, "schema": 1}, indent=2).encode()


@pytest.mark.parametrize("name", codec.SAVE_NAMES)
def test_legacy_migration_preserves_fields_and_bytes(tmp_path, name):
    store = save_store.Store(tmp_path)
    original = legacy({"unknown_field": {"values": [1, 2, 3]}, "value": 42})
    path = store.path(name)
    path.write_bytes(original)
    assert store.status(name) == ("legacy", "")
    assert store.read(name)["schema"] == 1
    assert path.read_bytes() == original
    assert not store.backup_directory.exists()
    assert store.migrate(name)
    assert store.status(name) == ("current", "")
    assert store.read(name) == {"unknown_field": {"values": [1, 2, 3]}, "value": 42, "schema": 2}
    saved = store.backup_directory / f"{name}-schema1-{codec.digest(original)}.json"
    assert saved.read_bytes() == original
    migrated = path.read_bytes()
    assert store.migrate(name)
    assert path.read_bytes() == migrated


def test_lazy_upgrade_on_write(tmp_path):
    store = save_store.Store(tmp_path)
    old = legacy({"master": 70})
    store.path("preferences").write_bytes(old)
    assert store.write("preferences", {"master": 80})
    assert store.read("preferences")["master"] == 80
    assert (store.backup_directory / "preferences-previous.json").read_bytes() == old


def test_rolling_previous_and_recovery(tmp_path):
    store = save_store.Store(tmp_path)
    assert store.write("checkpoint", {"gold": 100})
    old = store.path("checkpoint").read_bytes()
    assert store.write("checkpoint", {"gold": 200})
    newer = store.path("checkpoint").read_bytes()
    assert store.recover("checkpoint", "checkpoint-previous.json")
    assert store.path("checkpoint").read_bytes() == old
    archived = store.backup_directory / f"checkpoint-recovery-{codec.digest(newer)}.json"
    assert archived.read_bytes() == newer


@pytest.mark.parametrize(
    "raw",
    [
        b"{",
        b"[]",
        b'{"schema":true}',
        b'{"schema":1,"schema":1}',
        b'{"schema":1,"value":NaN}',
        b'{"schema":1,"value":1e999}',
        b'{"schema":99,"future":true}',
        b'{"schema":2,"kind":"records","payload":{},"sha256":"wrong"}',
    ],
)
def test_invalid_or_future_documents_are_protected(tmp_path, raw):
    store = save_store.Store(tmp_path)
    path = store.path("records")
    path.write_bytes(raw)
    assert store.read("records") is None
    assert store.last_error
    assert not store.write("records", {"levels": {}})
    assert not store.clear("records")
    assert not store.migrate("records")
    assert path.read_bytes() == raw
    assert not store.backup_directory.exists()


def test_checksum_detects_modification_and_kind_swap(tmp_path):
    store = save_store.Store(tmp_path)
    raw = codec.encode("checkpoint", {"gold": 100})
    doc = json.loads(raw)
    doc["payload"]["gold"] = 500
    store.path("checkpoint").write_text(json.dumps(doc), encoding="utf-8")
    assert store.status("checkpoint")[0] == "invalid"
    store.path("records").write_bytes(raw)
    assert store.status("records")[0] == "invalid"


def test_recover_corrupt_live_document(tmp_path):
    store = save_store.Store(tmp_path)
    assert store.write("preferences", {"master": 70})
    assert store.write("preferences", {"master": 90})
    broken = b"{broken"
    store.path("preferences").write_bytes(broken)
    assert store.recover("preferences", "preferences-previous.json")
    assert store.read("preferences")["master"] == 70
    archived = store.backup_directory / f"preferences-recovery-{codec.digest(broken)}.json"
    assert archived.read_bytes() == broken


def test_invalid_backup_refuses_recovery(tmp_path):
    store = save_store.Store(tmp_path)
    assert store.write("checkpoint", {"gold": 10})
    assert store.write("checkpoint", {"gold": 20})
    path = store.path("checkpoint")
    original = path.read_bytes()
    (store.backup_directory / "checkpoint-previous.json").write_bytes(b"{")
    assert not store.recover("checkpoint", "checkpoint-previous.json")
    assert path.read_bytes() == original


def test_path_traversal_rejected(tmp_path):
    store = save_store.Store(tmp_path)
    assert not store.write("../escape", {})
    assert not store.recover("records", "../records-previous.json")
    assert not list(tmp_path.iterdir())


def test_failed_backup_blocks_write(tmp_path, monkeypatch):
    store = save_store.Store(tmp_path)
    original = legacy({"gold": 100})
    store.path("checkpoint").write_bytes(original)

    def failed_write(*_):
        raise OSError("disk")

    monkeypatch.setattr(save_store, "atomic_write", failed_write)
    assert not store.write("checkpoint", {"gold": 200})
    assert store.path("checkpoint").read_bytes() == original


def test_failed_primary_replace_keeps_original(tmp_path, monkeypatch):
    store = save_store.Store(tmp_path)
    original = legacy({"gold": 100})
    store.path("checkpoint").write_bytes(original)
    real = save_store.os.replace

    def replace(source, destination):
        if destination == store.path("checkpoint"):
            raise OSError("simulated replace failure")
        real(source, destination)

    monkeypatch.setattr(save_store.os, "replace", replace)
    assert not store.write("checkpoint", {"gold": 200})
    assert store.path("checkpoint").read_bytes() == original
    assert (store.backup_directory / "checkpoint-previous.json").read_bytes() == original
    assert sorted(path.name for path in tmp_path.iterdir()) == ["backups", "checkpoint.json"]


def test_clear_retains_previous_and_does_not_auto_restore(tmp_path):
    store = save_store.Store(tmp_path)
    assert store.write("checkpoint", {"gold": 1})
    assert store.clear("checkpoint")
    assert store.read("checkpoint") is None
    assert store.status("checkpoint") == ("missing", "")
    assert (store.backup_directory / "checkpoint-previous.json").is_file()


def test_missing_documents_noop(tmp_path):
    store = save_store.Store(tmp_path)
    assert store.migrate("records")
    assert store.clear("records")
    assert store.read("records") is None
    assert not list(tmp_path.iterdir())
