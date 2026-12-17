"""Custom map validation and immutable storage regression tests."""

import pytest

from simple_tower_defense.core import custom_maps


def example():
    return {
        "name": "Test map",
        "columns": 26,
        "rows": 16,
        "tile_size": 40,
        "starting_gold": 250,
        "starting_lives": 20,
        "path": [[0, 2], [10, 2], [10, 9], [25, 9]],
    }


def test_round_trip(tmp_path):
    data = example()
    path = custom_maps.save_map(tmp_path, data)
    assert custom_maps.read_map(path) == data
    assert custom_maps.resolve(tmp_path, path.name) == path
    assert custom_maps.library(tmp_path) == [path]


def test_revision_preserves_old_map(tmp_path):
    data = example()
    first = custom_maps.save_map(tmp_path, data)
    data["starting_gold"] = 300
    second = custom_maps.save_map(tmp_path, data)
    assert first != second
    assert custom_maps.read_map(first)["starting_gold"] == 250


@pytest.mark.parametrize(
    "path",
    [
        [[1, 2], [25, 2]],
        [[0, 2], [24, 2]],
        [[0, 2], [25, 3]],
        [[0, 2], [0, 2], [25, 2]],
        [[0, 2], [10, 2], [5, 2], [25, 2]],
        [[0, 2], [10, 2], [10, 9], [5, 9], [5, 0], [25, 0]],
        [[0, 2], [25, 16]],
    ],
)
def test_invalid_paths(path):
    with pytest.raises(ValueError):
        custom_maps.validate({**example(), "path": path})


def test_tampered_file(tmp_path):
    path = custom_maps.save_map(tmp_path, example())
    path.write_text(path.read_text().replace("Test map", "Changed"), encoding="utf-8")
    with pytest.raises(ValueError):
        custom_maps.resolve(tmp_path, path.name)
    assert not custom_maps.library(tmp_path)


def test_traversal(tmp_path):
    with pytest.raises(ValueError):
        custom_maps.resolve(tmp_path, "../level_01.json")


def test_invalid_resources():
    with pytest.raises(ValueError):
        custom_maps.validate({**example(), "starting_lives": True})
