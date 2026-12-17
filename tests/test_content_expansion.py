"""Regression tests for v1.1.0 content."""

import json

import pygame
import pytest

from simple_tower_defense import settings
from simple_tower_defense.core import difficulty, persistence
from simple_tower_defense.core.tower_config import load_tower_configs
from simple_tower_defense.entities.enemy import Enemy
from simple_tower_defense.entities.projectile import Projectile
from simple_tower_defense.game import Game


@pytest.fixture
def game(monkeypatch):
    monkeypatch.setenv("SDL_VIDEODRIVER", "dummy")
    monkeypatch.setenv("SDL_AUDIODRIVER", "dummy")
    instance = Game()
    try:
        yield instance
    finally:
        pygame.quit()


def test_new_tower_configs():
    configs = load_tower_configs(settings.TOWERS_CONFIG)
    assert len(configs) == 7
    assert configs["rapid"].cooldown == 0.25
    assert configs["mortar"].splash_radius == 90


def test_guard_armor():
    data = json.loads(settings.ENEMIES_CONFIG.read_text(encoding="utf-8"))
    guard = Enemy([(0, 0), (500, 0)], **data["guard"])
    guard.take_damage(50)
    assert guard.health == 180


def test_switchback(game):
    path = settings.MAPS_DIRECTORY / "level_05.json"
    game.reset_level(path)
    assert path.name in difficulty.LEVELS
    assert len(game.waves) == 10
    assert "guard" in game.waves[2].enemies
    assert game.waves[-1].enemies[-1] == "boss"


def test_mortar_splash():
    config = load_tower_configs(settings.TOWERS_CONFIG)["mortar"]
    target = Enemy([(100, 0), (500, 0)])
    nearby = Enemy([(150, 0), (500, 0)])
    distant = Enemy([(210, 0), (500, 0)])
    projectile = Projectile((100, 0), target, 65, 220, config)
    projectile.update(0.1, [target, nearby, distant])
    assert (target.health, nearby.health, distant.health) == (35, 35, 100)


def test_new_tower_checkpoint(game):
    game.reset_level(settings.MAPS_DIRECTORY / "level_05.json", "Easy")
    game.select_tower_type("mortar")
    assert game.purchase_tower((0, 0))
    game.placement.get_tower((0, 0)).cycle_targeting()
    data = persistence.capture(game)
    game.reset_level(settings.DEFAULT_MAP)
    assert persistence.restore(game, data)
    assert game.current_map.name == "level_05.json"
    assert game.placement.get_tower((0, 0)).config.id == "mortar"
    assert game.placement.get_tower((0, 0)).targeting == "Last"


def test_sidebar_and_shortcut(game):
    buttons = list(game.tower_buttons.values())
    assert len(buttons) == 7
    assert all(not a.colliderect(b) for a, b in zip(buttons[:-1], buttons[1:], strict=True))
    assert buttons[-1].bottom < 382
    game.handle_game_event(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_7))
    assert game.selected_config.id == "mortar"
