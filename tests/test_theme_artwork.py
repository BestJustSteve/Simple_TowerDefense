"""Validate original Phase 8.2 PNGs and their in-game rendering."""

import hashlib
import json
import runpy
from pathlib import Path

import pygame
import pytest

from simple_tower_defense import settings
from simple_tower_defense.core import custom_maps, themes
from simple_tower_defense.core.game_map import GameMap
from simple_tower_defense.ui import sprites
from simple_tower_defense.ui.terrain_cache import TerrainCache

ROOT = Path(__file__).resolve().parents[1]
ART = ROOT / "assets" / "images"
NEW_THEMES = tuple(theme for theme in themes.THEMES if theme != themes.DEFAULT_ID)


@pytest.mark.parametrize("theme_id", NEW_THEMES)
def test_native_texture_variants(theme_id):
    """All eight native assets exist, are opaque, and have distinct pixels."""
    theme = themes.resolve(theme_id)
    hashes = set()
    for kind in ("grass", "path"):
        for variant in range(4):
            name = theme.terrain_asset(kind, variant)
            image = pygame.image.load(str(ART / f"{name}.png"))
            assert image.get_size() == (40, 40)
            assert pygame.image.tobytes(image, "RGBA")[3::4] == bytes([255]) * 1600
            hashes.add(hashlib.sha256(pygame.image.tobytes(image, "RGB")).hexdigest())
    assert len(hashes) == 8


@pytest.mark.parametrize("theme_id", NEW_THEMES)
def test_original_texture_generation(theme_id):
    """Checked-in pixels match the deterministic, dependency-free generator."""
    generator = runpy.run_path(str(ROOT / "tools" / "generate_theme_artwork.py"))
    theme = themes.resolve(theme_id)
    for kind in ("grass", "path"):
        for variant in range(4):
            name = theme.terrain_asset(kind, variant)
            image = pygame.image.load(str(ART / f"{name}.png"))
            assert pygame.image.tobytes(image, "RGB") == generator["rgb_pixels"](
                theme_id, kind, variant
            )


def board_for(tmp_path, theme_id):
    source = ROOT / "examples" / "themes" / f"{theme_id}.json"
    data = json.loads(source.read_text(encoding="utf-8"))
    return GameMap(custom_maps.save_map(tmp_path, data))


@pytest.mark.parametrize("theme_id", NEW_THEMES)
def test_actual_terrain_textures_render(tmp_path, theme_id):
    board = board_for(tmp_path, theme_id)
    screen = pygame.Surface((settings.SCREEN_WIDTH, settings.SCREEN_HEIGHT))
    sprites.draw_terrain(screen, board)
    for (x, y), kind in (((0, 0), "grass"), ((1, 3), "path"), ((1, 12), "path")):
        name = board.theme.terrain_asset(kind, (x * 17 + y * 31 + x * y) % 4)
        texture = sprites.sprite(name, 40)
        assert texture is not None
        # Sample away from road shoulder shading and the tile's outer perimeter.
        for px, py in ((10, 10), (20, 20), (30, 30)):
            pixel = (x * 40 + px, settings.HUD_HEIGHT + y * 40 + py)
            assert screen.get_at(pixel)[:3] == texture.get_at((px, py))[:3]


def test_cache_rebuilds_with_real_themed_art(tmp_path):
    board = board_for(tmp_path, "desert")
    screen = pygame.Surface((settings.SCREEN_WIDTH, settings.SCREEN_HEIGHT))
    cache = TerrainCache()
    cache.draw(screen, board, sprites.draw_terrain)
    first = screen.get_at((20, settings.HUD_HEIGHT + 20))
    cache.draw(screen, board, sprites.draw_terrain)
    assert cache.builds == 1
    board.theme = themes.resolve("frozen_highlands")
    cache.draw(screen, board, sprites.draw_terrain)
    second = screen.get_at((20, settings.HUD_HEIGHT + 20))
    assert cache.builds == 2 and first != second
    assert second[:3] == sprites.sprite("frozen_highlands_grass_0", 40).get_at((20, 20))[:3]


def test_generator_only_writes_new_theme_art(tmp_path):
    generator = runpy.run_path(str(ROOT / "tools" / "generate_theme_artwork.py"))
    old = tmp_path / "grass_0.png"
    old.write_bytes(b"protected legacy artwork")
    paths = generator["generate"](tmp_path)
    assert len(paths) == 32
    assert len(set(paths)) == 32
    assert old.read_bytes() == b"protected legacy artwork"
    for path in paths:
        assert path.read_bytes() == (ART / path.name).read_bytes() or (
            pygame.image.tobytes(pygame.image.load(str(path)), "RGB")
            == pygame.image.tobytes(pygame.image.load(str(ART / path.name)), "RGB")
        )
