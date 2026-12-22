"""Multiple-route validation and legacy map compatibility."""

import hashlib
import json
from types import SimpleNamespace

import pytest

from simple_tower_defense.core import custom_maps, routes


def map_data():
    return {
        "name": "Two lanes",
        "columns": 26,
        "rows": 16,
        "tile_size": 40,
        "starting_gold": 250,
        "starting_lives": 20,
        "path": [[0, 3], [25, 3]],
    }


def test_legacy_map_identifier():
    data = map_data()
    raw = json.dumps(data, sort_keys=True, ensure_ascii=True)
    expected = "custom_" + hashlib.sha256(raw.encode()).hexdigest() + ".json"
    assert custom_maps.filename(data) == expected
    assert custom_maps.filename({**data, "additional_paths": []}) == expected
    assert custom_maps.validate(data) == data


def test_multiple_route_roundtrip(tmp_path):
    data = map_data()
    data["additional_paths"] = [[[0, 12], [25, 12]]]
    path = custom_maps.save_map(tmp_path, data)
    assert path.name != custom_maps.filename(map_data())
    assert custom_maps.read_map(path) == data
    assert custom_maps.resolve(tmp_path, path.name) == path
    assert custom_maps.save_map(tmp_path, data) == path


def test_four_routes_allowed():
    data = map_data()
    data["additional_paths"] = [[[0, y], [25, y]] for y in (5, 8, 12)]
    assert custom_maps.validate(data) == data


@pytest.mark.parametrize(
    "additional",
    [
        None,
        [[]],
        [[[1, 12], [25, 12]]],
        [[[0, 12], [24, 12]]],
        [[[0, 12], [25, 11]]],
        [[[0, 12], [26, 12]]],
        [[[0, 12], [5, 12], [3, 12], [25, 12]]],
        [[[0, 12], [5, 12], [5, 2], [25, 2]]],
        [[[0, 3], [25, 3]]],
        [[[0, y], [25, y]] for y in (5, 7, 9, 12)],
    ],
)
def test_invalid_routes_rejected(additional):
    with pytest.raises(ValueError):
        custom_maps.validate({**map_data(), "additional_paths": additional})


def test_attach_route_geometry(tmp_path):
    data = {**map_data(), "additional_paths": [[[0, 4], [25, 4]]]}
    path = custom_maps.save_map(tmp_path, data)
    primary = {(x, 3) for x in range(26)}
    board = SimpleNamespace(
        columns=26,
        rows=16,
        path=data["path"],
        path_tiles=primary,
        grid_to_pixel=lambda point: (point[0] * 40 + 20, point[1] * 40 + 100),
        get_waypoints=lambda: [(20, 220), (1020, 220)],
    )
    routes.attach_routes(board, path)
    assert len(board.path_tiles) == 52
    assert board.spawn_tiles == {(0, 3), (0, 4)}
    assert board.exit_tiles == {(25, 3), (25, 4)}
    assert (10, 4) not in board.tile_routes[(10, 3)]
    assert routes.pixel_routes(board) == [
        [(20, 220), (1020, 220)],
        [(20, 260), (1020, 260)],
    ]
