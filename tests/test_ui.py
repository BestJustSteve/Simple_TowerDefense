"""Headless tests for menu navigation and game state."""

from collections.abc import Iterator

import pygame
import pytest

from simple_tower_defense import settings
from simple_tower_defense.game import Game
from simple_tower_defense.ui.menu import Screen


@pytest.fixture
def game(monkeypatch: pytest.MonkeyPatch) -> Iterator[Game]:
    monkeypatch.setenv("SDL_VIDEODRIVER", "dummy")
    monkeypatch.setenv("SDL_AUDIODRIVER", "dummy")
    instance = Game()
    try:
        yield instance
    finally:
        pygame.quit()


def test_pause_stops_spawning(game):
    game.start_wave()
    pending = game.spawner.remaining_enemies
    game.screen_state = Screen.PAUSED
    game.update(5.0)
    assert game.spawner.remaining_enemies == pending
    assert not game.enemies


def test_resume(game):
    game.screen_state = Screen.PAUSED
    game.menu.handle(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_ESCAPE))
    assert game.screen_state == Screen.PLAYING


def test_speed_cycle(game):
    for expected in (2, 3, 1):
        game.cycle_speed()
        assert game.speed == expected


def test_restart(game):
    game.select_tower_type("arrow")
    assert game.purchase_tower((0, 0))
    game.start_wave()
    game.lives = 1
    game.speed = 3
    game.menu.restart()
    assert game.gold == game.game_map.starting_gold
    assert game.lives == game.game_map.starting_lives
    assert game.wave == 1
    assert not game.placement.towers
    assert not game.spawner.is_active
    assert not game.projectiles
    assert game.speed == 1


def test_second_map(game):
    game.reset_level(settings.MAPS_DIRECTORY / "level_02.json")
    assert game.game_map.name == "Crossroads"
    assert game.game_map.path[0] == (0, 12)
    assert game.screen_state == Screen.PLAYING


def test_settings_return(game):
    game.screen_state = Screen.PAUSED
    game.menu.open_settings()
    assert game.screen_state == Screen.SETTINGS
    game.menu.toggle_fps()
    assert not game.show_fps
    game.menu.handle(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_ESCAPE))
    assert game.screen_state == Screen.PAUSED


def test_defeat_screen(game):
    game.lives = 0
    game.update(0.0)
    assert game.game_over
    assert game.screen_state == Screen.RESULT


def test_victory_screen(game):
    game.wave = len(game.waves)
    game.wave_active = True
    game.update(0.0)
    assert game.victory
    assert game.screen_state == Screen.RESULT
