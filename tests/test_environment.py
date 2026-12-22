"""Phase 8.4: original scenery, deterministic placement and bounded ambient rendering."""

import json
import random
import runpy
from pathlib import Path

import pygame
import pytest

from simple_tower_defense import settings
from simple_tower_defense.core import custom_maps, difficulty, persistence, themes
from simple_tower_defense.core.game_map import GameMap
from simple_tower_defense.game import Game
from simple_tower_defense.ui import environment

ROOT = Path(__file__).resolve().parents[1]


@pytest.fixture
def game(monkeypatch):
    monkeypatch.setenv("SDL_VIDEODRIVER", "dummy")
    monkeypatch.setenv("SDL_AUDIODRIVER", "dummy")
    instance = Game()
    try:
        yield instance
    finally:
        pygame.quit()


@pytest.mark.parametrize("theme", themes.THEMES)
def test_artwork_and_generator(theme):
    generator = runpy.run_path(str(ROOT / "tools" / "generate_decoration_artwork.py"))
    names = environment.decoration_names(theme)
    assert len(names) == 3
    images = set()
    for name, kind in zip(names, generator["PALETTES"][theme], strict=True):
        image = pygame.image.load(str(settings.ASSETS_DIRECTORY / "images" / f"{name}.png"))
        assert image.get_size() == (40, 40)
        pixels = pygame.image.tobytes(image, "RGBA")
        assert 0 in pixels[3::4] and 255 in pixels[3::4]
        assert pixels == pygame.image.tobytes(generator["artwork"](kind), "RGBA")
        images.add(pixels)
    assert len(images) == 3


def test_generator_does_not_change_existing_art(tmp_path):
    generator = runpy.run_path(str(ROOT / "tools" / "generate_decoration_artwork.py"))
    original = tmp_path / "grass_0.png"
    original.write_bytes(b"original")
    assert len(generator["generate"](tmp_path)) == 15
    assert original.read_bytes() == b"original"


@pytest.mark.parametrize("filename", difficulty.LEVELS)
def test_layout_deterministic_and_buildable(filename):
    path = settings.MAPS_DIRECTORY / filename
    board = GameMap(path)
    original_path = board.path_tiles.copy()
    rng_state = random.getstate()
    first = environment.Environment(board)
    second = environment.Environment(GameMap(path))
    assert random.getstate() == rng_state
    assert first.decorations == second.decorations
    assert first.particles == second.particles
    assert 0 < len(first.decorations) <= environment.MAX_DECORATIONS
    assert len(first.particles) <= environment.MAX_PARTICLES
    tiles = [item.tile for item in first.decorations]
    assert len(tiles) == len(set(tiles))
    assert all(board.is_buildable(tile) for tile in tiles)
    assert not set(tiles) & board.path_tiles
    assert board.path_tiles == original_path


def test_custom_map_identity_preserved(tmp_path):
    path = ROOT / "examples" / "themes" / "desert.json"
    data = json.loads(path.read_text(encoding="utf-8"))
    saved = custom_maps.save_map(tmp_path, data)
    content = saved.read_bytes()
    board = GameMap(saved)
    scenery = environment.Environment(board)
    assert scenery.decorations
    assert saved == custom_maps.save_map(tmp_path, data)
    assert saved.read_bytes() == content


def test_ambient_animation_is_bounded_and_does_not_allocate_new_particles():
    scene = environment.Environment(GameMap(settings.DEFAULT_MAP))
    particles = scene.particles
    images = scene.particle_images
    scene.advance(-1)
    assert scene.elapsed == 0
    scene.advance(100)
    assert scene.elapsed == 0.05
    for _ in range(100):
        scene.advance(0.01)
    assert scene.elapsed == pytest.approx(1.05)
    assert scene.particles is particles
    assert scene.particle_images is images


def test_draw_preserves_hud_and_sidebar_and_moves_particles():
    scene = environment.Environment(GameMap(settings.DEFAULT_MAP))
    screen = pygame.Surface((settings.SCREEN_WIDTH, settings.SCREEN_HEIGHT))
    screen.fill((0, 0, 0))
    occupied = {item.tile for item in scene.decorations}
    scene.draw(screen, occupied)
    first = pygame.image.tobytes(screen, "RGB")
    for _ in range(20):
        scene.advance(0.05)
    screen.fill((0, 0, 0))
    scene.draw(screen, occupied)
    assert pygame.image.tobytes(screen, "RGB") != first
    hud = screen.subsurface((0, 0, settings.SCREEN_WIDTH, settings.HUD_HEIGHT))
    assert not any(pygame.image.tobytes(hud, "RGB"))
    sidebar = screen.subsurface(
        (settings.MAP_WIDTH, 0, settings.SIDEBAR_WIDTH, settings.SCREEN_HEIGHT)
    )
    assert not any(pygame.image.tobytes(sidebar, "RGB"))


def test_missing_art_fails_softly(monkeypatch):
    scene = environment.Environment(GameMap(settings.DEFAULT_MAP))
    scene.particles = ()
    monkeypatch.setattr(environment, "sprite", lambda *_: None)
    screen = pygame.Surface((settings.SCREEN_WIDTH, settings.SCREEN_HEIGHT))
    screen.fill((4, 7, 9))
    before = pygame.image.tobytes(screen, "RGB")
    scene.draw(screen, {})
    assert pygame.image.tobytes(screen, "RGB") == before


def test_tower_hides_decoration_and_sale_restores_it(game):
    scene = game.environment
    tile = scene.decorations[0].tile
    scene.particles = ()
    screen = pygame.Surface((settings.SCREEN_WIDTH, settings.SCREEN_HEIGHT))
    rect = pygame.Rect(
        tile[0] * scene.size, settings.HUD_HEIGHT + tile[1] * scene.size, scene.size, scene.size
    )

    def sample():
        screen.fill((0, 0, 0))
        scene.draw(screen, game.placement.towers)
        return pygame.image.tobytes(screen.subsurface(rect), "RGB")

    visible = sample()
    assert any(visible)
    game.select_tower_type("arrow")
    assert game.purchase_tower(tile)
    assert not any(sample())
    game.selected_tower = game.placement.towers[tile]
    game.sell_selected()
    assert sample() == visible


def test_checkpoint_restores_layout_without_new_save_fields(game):
    game.reset_level(settings.MAPS_DIRECTORY / "level_10.json")
    original = game.environment
    before = persistence.capture(game)
    original.advance(0.05)
    assert persistence.capture(game) == before
    assert game.save_checkpoint() and game.continue_game()
    assert game.environment is not original
    assert game.environment.decorations == original.decorations
    assert game.environment.elapsed == 0
    assert game.game_map.theme.id == "volcanic_wasteland"


def test_environment_draw_does_not_rebuild_terrain_cache(game):
    game.render()
    builds = game.terrain_cache.builds
    game.environment.advance(0.05)
    game.render()
    assert game.terrain_cache.builds == builds


def test_frame_clock_is_independent_of_speed_and_pauses(game, monkeypatch):
    from simple_tower_defense.ui.menu import Screen

    states = iter(
        ((Screen.PLAYING, 1), (Screen.PLAYING, 3), (Screen.PAUSED, 3), (Screen.PLAYING, 2))
    )

    def events():
        game.screen_state, game.speed = next(states)
        if game.speed == 2:
            game.running = False

    class Clock:
        def tick(self, fps):
            return 20

    steps = []
    game.clock = Clock()
    monkeypatch.setattr(game, "handle_events", events)
    monkeypatch.setattr(game, "update", steps.append)
    monkeypatch.setattr(game, "render", lambda: None)
    monkeypatch.setattr(game, "save_preferences", lambda: None)
    game.run()
    assert len(steps) == 6
    assert game.environment.elapsed == pytest.approx(0.06)
