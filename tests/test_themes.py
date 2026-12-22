"""Theme registry, rendering, map identity and checkpoint regressions."""

import hashlib
import json
from pathlib import Path

import pygame
import pytest

from simple_tower_defense import settings
from simple_tower_defense.core import custom_maps, themes
from simple_tower_defense.core.game_map import GameMap
from simple_tower_defense.game import Game
from simple_tower_defense.ui import sprites
from simple_tower_defense.ui.terrain_cache import TerrainCache

EXAMPLES = Path(__file__).resolve().parents[1] / "examples" / "themes"


def example(theme_id="grasslands"):
    return json.loads((EXAMPLES / f"{theme_id}.json").read_text(encoding="utf-8"))


def board_for(tmp_path, theme_id):
    return GameMap(custom_maps.save_map(tmp_path, example(theme_id)))


@pytest.fixture
def game(monkeypatch):
    monkeypatch.setenv("SDL_VIDEODRIVER", "dummy")
    monkeypatch.setenv("SDL_AUDIODRIVER", "dummy")
    instance = Game()
    try:
        yield instance
    finally:
        pygame.quit()


def test_original_maps_keep_grasslands():
    for index in range(1, 6):
        board = GameMap(settings.MAPS_DIRECTORY / f"level_{index:02}.json")
        assert board.theme is themes.DEFAULT
    assert themes.DEFAULT.ground == settings.MAP_COLOR
    assert themes.DEFAULT.road == settings.PATH_COLOR
    assert themes.DEFAULT.grid == settings.GRID_COLOR
    assert themes.DEFAULT.terrain_asset("grass", 0) == "grass_0"


@pytest.mark.parametrize("theme_id", list(themes.THEMES))
def test_valid_theme_and_example(tmp_path, theme_id):
    path = custom_maps.save_map(tmp_path, example(theme_id))
    board = GameMap(path)
    assert board.theme is themes.resolve(theme_id)
    assert custom_maps.resolve(tmp_path, path.name) == path
    assert len(board.routes) == 2
    assert board.is_buildable((0, 0))
    assert not board.is_buildable((0, 3))
    assert not board.is_buildable((0, 12))
    prefix = "" if theme_id == "grasslands" else theme_id + "_"
    assert board.theme.terrain_asset("path", 2) == prefix + "path_2"


@pytest.mark.parametrize("invalid", ["", "../grasslands", "Desert", None, [], 1])
def test_invalid_theme_rejected(tmp_path, invalid):
    data = {**example(), "theme": invalid}
    with pytest.raises(ValueError, match="Unknown battlefield theme"):
        custom_maps.validate(data)
    raw_path = tmp_path / "invalid.json"
    raw_path.write_text(json.dumps(data), encoding="utf-8")
    with pytest.raises(ValueError, match="Unknown battlefield theme"):
        GameMap(raw_path)


def test_default_theme_does_not_change_legacy_identity(tmp_path):
    data = example()
    data.pop("theme")
    original = (
        "custom_"
        + hashlib.sha256(json.dumps(data, sort_keys=True, ensure_ascii=True).encode()).hexdigest()
        + ".json"
    )
    assert custom_maps.filename(data) == original
    assert custom_maps.filename({**data, "theme": "grasslands"}) == original
    assert custom_maps.save_map(tmp_path, data).name == original
    assert "theme" not in custom_maps.read_map(tmp_path / original)


def test_themed_revision_changes_identity_without_touching_original(tmp_path):
    data = example()
    data.pop("theme")
    first = custom_maps.save_map(tmp_path, data)
    original = first.read_bytes()
    second = custom_maps.save_map(tmp_path, {**data, "theme": "desert"})
    assert first != second
    assert first.read_bytes() == original
    assert custom_maps.read_map(second)["theme"] == "desert"
    assert custom_maps.library(tmp_path) == sorted([first, second])


@pytest.mark.parametrize("theme_id", list(themes.THEMES))
def test_fallback_renders_ground_roads_and_all_endpoints(tmp_path, monkeypatch, theme_id):
    board = board_for(tmp_path, theme_id)
    monkeypatch.setattr(sprites, "sprite", lambda *_: None)
    screen = pygame.Surface((settings.SCREEN_WIDTH, settings.SCREEN_HEIGHT))
    sprites.draw_terrain(screen, board)

    def center(point):
        return screen.get_at(tuple(map(int, board.grid_to_pixel(point))))[:3]

    assert center((0, 0)) == board.theme.ground
    assert center((1, 3)) == board.theme.road
    assert center((1, 12)) == board.theme.road
    assert center((0, 3)) == center((0, 12)) == settings.SPAWN_COLOR
    assert center((25, 6)) == center((25, 12)) == settings.EXIT_COLOR


def test_themed_texture_lookup_and_shared_endpoints(tmp_path, monkeypatch):
    board = board_for(tmp_path, "desert")
    calls = []
    swatch = pygame.Surface((40, 40))
    swatch.fill((8, 12, 16))

    def load(name, size):
        calls.append((name, size))
        return swatch if name.startswith("desert_grass_") else None

    monkeypatch.setattr(sprites, "sprite", load)
    screen = pygame.Surface((settings.SCREEN_WIDTH, settings.SCREEN_HEIGHT))
    sprites.draw_terrain(screen, board)
    assert ("desert_grass_0", 40) in calls
    assert ("spawn", 40) in calls and ("exit", 40) in calls
    assert all(name.startswith("desert_") or name in ("spawn", "exit") for name, _ in calls)
    assert screen.get_at((20, settings.HUD_HEIGHT + 20))[:3] == (8, 12, 16)


def test_theme_shoulder_cache_isolation():
    edges = (True, False, False, False)
    grass = sprites.route_border(40, edges)
    color = themes.resolve("desert").shoulder
    desert = sprites.route_border(40, edges, color)
    assert grass is not desert
    assert desert.get_at((20, 0)) == pygame.Color(*color)
    assert desert.get_at((39, 20)).a == 0
    assert sprites.route_border(40, edges, color) is desert


def test_terrain_cache_invalidates_on_theme_change(tmp_path, monkeypatch):
    monkeypatch.setattr(sprites, "sprite", lambda *_: None)
    board = board_for(tmp_path, "desert")
    screen = pygame.Surface((settings.SCREEN_WIDTH, settings.SCREEN_HEIGHT))
    cache = TerrainCache()
    cache.draw(screen, board, sprites.draw_terrain)
    cache.draw(screen, board, sprites.draw_terrain)
    assert cache.builds == 1
    board.theme = themes.resolve("frozen_highlands")
    cache.draw(screen, board, sprites.draw_terrain)
    assert cache.builds == 2
    assert screen.get_at((20, settings.HUD_HEIGHT + 20))[:3] == board.theme.ground
    cache.clear()
    assert cache.theme is None


def test_imported_theme_editor_and_checkpoint_roundtrip(game):
    inbox = game.editor.directory.parent / "map_imports"
    inbox.mkdir(parents=True)
    path = inbox / "frozen.json"
    path.write_text(json.dumps(example("frozen_highlands")), encoding="utf-8")
    game.editor.import_maps()
    game.editor.load()
    assert game.editor.theme.id == "frozen_highlands"
    assert game.editor.data()["theme"] == "frozen_highlands"
    stored = game.editor.save()
    game.editor.draw()
    game.editor.play("Classic")
    assert game.current_map == stored
    assert game.game_map.theme.id == "frozen_highlands"
    assert len(game.waves) == 2
    assert game.save_checkpoint() and game.continue_game()
    assert game.game_map.theme.id == "frozen_highlands"
    assert game.current_map == stored
    game.render()
    game.start_wave()
    spawned = game.spawner.update(10000)
    assert len(spawned) == 6
    assert spawned[0].position.y != spawned[1].position.y


def test_legacy_checkpoint_still_restores_default_theme(game):
    assert game.save_checkpoint()
    assert game.continue_game()
    assert game.game_map.theme is themes.DEFAULT
    game.render()
