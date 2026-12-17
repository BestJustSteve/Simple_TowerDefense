"""Resource paths must work independently of the working directory."""

import sys

from simple_tower_defense.resources import resource_root


def test_source_resources(monkeypatch, tmp_path):
    monkeypatch.chdir(tmp_path)
    assert (resource_root() / "data" / "maps" / "level_01.json").is_file()


def test_frozen_resources(monkeypatch, tmp_path):
    monkeypatch.setattr(sys, "frozen", True, raising=False)
    monkeypatch.setattr(sys, "_MEIPASS", str(tmp_path), raising=False)
    assert resource_root() == tmp_path
