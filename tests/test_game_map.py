"""Tests for tile-based map management."""

from simple_tower_defense import settings
from simple_tower_defense.core.game_map import GameMap


def test_map_loads() -> None:
    game_map = GameMap(settings.DEFAULT_MAP)

    assert game_map.columns == 26
    assert game_map.rows == 16
    assert game_map.tile_size == 40


def test_path_tiles() -> None:
    game_map = GameMap(settings.DEFAULT_MAP)

    assert (0, 3) in game_map.path_tiles
    assert (3, 3) in game_map.path_tiles
    assert (6, 7) in game_map.path_tiles
    assert (25, 9) in game_map.path_tiles


def test_buildable_tiles() -> None:
    game_map = GameMap(settings.DEFAULT_MAP)

    assert game_map.is_buildable((0, 0))
    assert not game_map.is_buildable((0, 3))
    assert not game_map.is_buildable((-1, 0))
    assert not game_map.is_buildable((26, 16))


def test_grid_conversion() -> None:
    game_map = GameMap(settings.DEFAULT_MAP)

    assert game_map.grid_to_pixel((0, 0)) == (20, 100)
    assert game_map.pixel_to_grid((20, 100)) == (0, 0)
