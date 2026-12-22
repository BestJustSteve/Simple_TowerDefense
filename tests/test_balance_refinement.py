"""Phase 8.6: tuned tower roles, unchanged economy and exact rendering caches."""

import json
import runpy
from pathlib import Path

import pygame
import pytest

from simple_tower_defense import settings
from simple_tower_defense.core import difficulty, persistence
from simple_tower_defense.core.tower_config import load_tower_configs
from simple_tower_defense.entities.enemy import Enemy
from simple_tower_defense.entities.tower import TARGETING, Tower
from simple_tower_defense.game import Game
from simple_tower_defense.ui.sprites import cardinal_rotation, range_overlay, sprite

ROOT = Path(__file__).resolve().parents[1]
COSTS = {
    "arrow": 50,
    "cannon": 100,
    "frost": 150,
    "lightning": 200,
    "sniper": 250,
    "rapid": 125,
    "mortar": 225,
}


@pytest.fixture
def game(monkeypatch):
    monkeypatch.setenv("SDL_VIDEODRIVER", "dummy")
    monkeypatch.setenv("SDL_AUDIODRIVER", "dummy")
    instance = Game()
    try:
        yield instance
    finally:
        pygame.quit()


@pytest.mark.parametrize(
    ("kind", "damage", "cooldown"),
    [
        ("arrow", 25, 0.8),
        ("cannon", 55, 1.5),
        ("frost", 15, 1.0),
        ("lightning", 42, 1.2),
        ("sniper", 120, 2.5),
        ("rapid", 15, 0.25),
        ("mortar", 65, 2.8),
    ],
)
def test_tuned_config_and_original_purchase_price(kind, damage, cooldown):
    config = load_tower_configs(settings.TOWERS_CONFIG)[kind]
    assert config.damage == damage
    assert config.cooldown == cooldown
    assert config.cost == COSTS[kind]


@pytest.mark.parametrize("kind", ("cannon", "lightning", "sniper", "rapid"))
def test_existing_specialized_checkpoint_retains_investment(game, kind):
    cost = COSTS[kind]
    upgrade = (cost * 3 + 3) // 4
    old_investment = cost * 2 + upgrade * 2
    snapshot = {
        "map": "level_01.json",
        "difficulty": "Normal",
        "game_mode": "Classic",
        "gold": 50,
        "lives": 20,
        "wave": 3,
        "kills": 25,
        "towers": [
            {
                "type": kind,
                "tile": [0, 0],
                "level": 3,
                "targeting": "Strongest",
                "specialization": "power",
            }
        ],
    }
    assert persistence.restore(game, snapshot)
    tower = game.placement.towers[(0, 0)]
    assert tower.invested == old_investment
    assert tower.sell_value == old_investment * 70 // 100
    assert tower.targeting == "Strongest"
    assert tower.specialization == "power"
    assert game.gold == 50 and game.wave == 3


@pytest.mark.parametrize("angle", (0, 90, -90, 180))
def test_cardinal_rotation_pixel_parity(angle):
    art = sprite("enemy_guard", 32)
    expected = pygame.transform.rotate(art, angle)
    actual = cardinal_rotation(art, angle)
    assert actual is cardinal_rotation(art, angle)
    assert actual.get_size() == expected.get_size()
    assert pygame.image.tobytes(actual, "RGBA") == pygame.image.tobytes(expected, "RGBA")


def test_range_overlay_pixel_parity_and_bounds():
    radius = 300
    expected = pygame.Surface((radius * 2 + 2, radius * 2 + 2), pygame.SRCALPHA)
    pygame.draw.circle(
        expected,
        (*settings.TOWER_RANGE_COLOR, settings.TOWER_RANGE_ALPHA),
        (radius + 1, radius + 1),
        radius,
    )
    pygame.draw.circle(
        expected, (*settings.TOWER_RANGE_COLOR, 160), (radius + 1, radius + 1), radius, 1
    )
    actual = range_overlay(radius)
    assert actual is range_overlay(radius)
    assert pygame.image.tobytes(actual, "RGBA") == pygame.image.tobytes(expected, "RGBA")
    for size in range(10, 30):
        range_overlay(size)
    assert range_overlay.cache_info().currsize <= 8
    assert cardinal_rotation.cache_info().currsize <= 32


@pytest.mark.parametrize("mode", TARGETING)
def test_targeting_matches_original_selection(mode):
    tower = Tower((0, 0), (0, 0), load_tower_configs(settings.TOWERS_CONFIG)["arrow"])
    tower.targeting = mode
    enemies = [
        Enemy([(x, 0), (500, 0)], health=health)
        for x, health in ((120, 100), (20, 35), (20, 35), (80, 150), (121, 200))
    ]
    dead = Enemy([(10, 0), (500, 0)])
    dead.health = 0
    exited = Enemy([(5, 0), (500, 0)])
    exited.reached_exit = True
    enemies.extend((dead, exited))
    candidates = [e for e in enemies if e.is_alive and not e.reached_exit and tower.is_in_range(e)]
    selector, key = {
        "First": (max, lambda e: -e.remaining_distance),
        "Last": (min, lambda e: -e.remaining_distance),
        "Closest": (min, lambda e: tower.position.distance_squared_to(e.position)),
        "Strongest": (max, lambda e: e.health),
        "Weakest": (min, lambda e: e.health),
    }[mode]
    assert tower.acquire_target(enemies) is selector(candidates, key=key)


def test_probe_is_deterministic_and_preserves_player_directory(monkeypatch, tmp_path):
    tool = runpy.run_path(str(ROOT / "tools" / "playtest_balance.py"))
    player = tmp_path / "player"
    player.mkdir()
    marker = player / "records.json"
    marker.write_text("untouched", encoding="utf-8")
    monkeypatch.setenv("SIMPLE_TOWER_DEFENSE_SAVE_DIR", str(player))
    with tool["isolated_game"]() as instance:
        first = tool["probe"](instance, "level_01.json", "Classic", "Normal", "mixed", 1)
        second = tool["probe"](instance, "level_01.json", "Classic", "Normal", "mixed", 1)
        assert first == second
        assert first.waves == 1
        assert first.outcome == "wave limit"
    import os

    assert os.environ["SIMPLE_TOWER_DEFENSE_SAVE_DIR"] == str(player)
    assert marker.read_text(encoding="utf-8") == "untouched"


@pytest.mark.parametrize("level", difficulty.LEVELS)
def test_builtin_wave_and_resource_bounds(level):
    # Validate the untouched content across all ten maps and difficulty profiles.
    data = json.loads((settings.MAPS_DIRECTORY / level).read_text(encoding="utf-8"))
    assert 50 <= data["starting_gold"] <= 10000
    assert 2 <= data["starting_lives"] <= 100
    waves = json.loads(
        difficulty.wave_path(settings.MAPS_DIRECTORY / level).read_text(encoding="utf-8")
    )
    assert len(waves) == 10
    assert all(w["interval"] > 0 and sum(g["count"] for g in w["groups"]) <= 250 for w in waves)
