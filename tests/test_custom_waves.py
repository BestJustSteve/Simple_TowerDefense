"""Validation, group sequencing and immutable custom map compatibility."""

import json

import pytest

from simple_tower_defense.core import custom_maps, custom_waves


def sample():
    return [
        {
            "interval": 0.5,
            "groups": [
                {"enemy": "grunt", "count": 2},
                {"enemy": "boss", "count": 1},
                {"enemy": "runner", "count": 3},
            ],
        },
        custom_waves.new_wave(),
    ]


def map_data():
    return {
        "name": "Custom waves",
        "columns": 26,
        "rows": 16,
        "tile_size": 40,
        "starting_gold": 250,
        "starting_lives": 20,
        "path": [[0, 3], [25, 3]],
        "additional_paths": [[[0, 12], [25, 12]]],
    }


def test_compile_preserves_group_order():
    types = dict.fromkeys(custom_waves.ENEMY_TYPES, {})
    wave = custom_waves.compile_waves(sample(), types)[0]
    assert wave.interval == 0.5
    assert wave.enemies == ("grunt", "grunt", "boss", "runner", "runner", "runner")


def test_validation_independent():
    original = sample()
    clean = custom_waves.validate(original)
    clean[0]["groups"][0]["count"] = 7
    assert original[0]["groups"][0]["count"] == 2


@pytest.mark.parametrize(
    "raw",
    [
        None,
        [],
        [custom_waves.new_wave()] * 31,
        [{"interval": True, "groups": [{"enemy": "grunt", "count": 1}]}],
        [{"interval": float("nan"), "groups": [{"enemy": "grunt", "count": 1}]}],
        [{"interval": 0.01, "groups": [{"enemy": "grunt", "count": 1}]}],
        [{"interval": 11, "groups": [{"enemy": "grunt", "count": 1}]}],
        [{"interval": 1, "groups": []}],
        [{"interval": 1, "groups": [{"enemy": "grunt", "count": 1}] * 13}],
        [{"interval": 1, "groups": [{"enemy": "unknown", "count": 1}]}],
        [{"interval": 1, "groups": [{"enemy": "grunt", "count": True}]}],
        [{"interval": 1, "groups": [{"enemy": "grunt", "count": 0}]}],
        [{"interval": 1, "groups": [{"enemy": "grunt", "count": 126}] * 2}],
    ],
)
def test_invalid_definition(raw):
    with pytest.raises(ValueError):
        custom_waves.validate(raw)


def test_map_roundtrip_and_content_identity(tmp_path):
    data = map_data()
    original = custom_maps.save_map(tmp_path, data)
    custom = custom_maps.save_map(tmp_path, {**data, "waves": sample()})
    assert original != custom
    assert custom_maps.read_map(original) == data
    assert custom_maps.read_map(custom)["waves"] == sample()
    changed = sample()
    changed[0]["interval"] = 0.6
    assert custom_maps.save_map(tmp_path, {**data, "waves": changed}) != custom
    assert custom_maps.resolve(tmp_path, custom.name) == custom


def test_legacy_map_does_not_gain_wave_field():
    assert custom_maps.validate(map_data()) == map_data()


def test_invalid_embedded_waves():
    with pytest.raises(ValueError):
        custom_maps.validate({**map_data(), "waves": []})


def test_standalone_roundtrip(tmp_path):
    original = sample()
    path = custom_waves.export(tmp_path, original)
    assert custom_waves.read(path) == original
    assert custom_waves.export(tmp_path, original) == path


def test_oversized_file(tmp_path):
    path = tmp_path / "waves.json"
    path.write_text(" " * 65537, encoding="utf-8")
    with pytest.raises(ValueError):
        custom_waves.read(path)


@pytest.mark.parametrize("mode", ["Classic", "Endless", "Campaign"])
def test_mode_selection(tmp_path, mode):
    path = custom_maps.save_map(tmp_path, {**map_data(), "waves": sample()})
    fallback = tmp_path / "default.json"
    fallback.write_text(json.dumps([custom_waves.new_wave()]), encoding="utf-8")
    types = dict.fromkeys(custom_waves.ENEMY_TYPES, {})
    result = custom_waves.for_map(path, fallback, types, mode)
    assert len(result) == (2 if mode == "Classic" else 1)
