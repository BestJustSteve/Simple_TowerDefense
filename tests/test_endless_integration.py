"""Headless integration tests for survival mode."""

import pygame
import pytest

from simple_tower_defense import settings
from simple_tower_defense.core import persistence
from simple_tower_defense.game import Game
from simple_tower_defense.ui.menu import Screen


@pytest.fixture
def game(monkeypatch):
    monkeypatch.setenv("SDL_VIDEODRIVER", "dummy")
    monkeypatch.setenv("SDL_AUDIODRIVER", "dummy")
    instance = Game()
    try:
        yield instance
    finally:
        pygame.quit()


def test_wave_ten_does_not_end_survival(game):
    game.reset_level(settings.DEFAULT_MAP, "Normal", "Endless")
    game.wave = 10
    game.wave_active = True
    game.update_wave()
    assert game.wave == 11 and not game.victory
    assert game.store.read("checkpoint")["wave"] == 11
    game.start_wave()
    assert game.spawner.is_active


def test_survival_checkpoint_and_restart(game):
    game.reset_level(settings.DEFAULT_MAP, "Hard", "Endless")
    game.wave = 25
    assert game.save_checkpoint()
    game.reset_level(settings.DEFAULT_MAP)
    assert game.continue_game()
    assert (game.game_mode, game.difficulty, game.wave) == ("Endless", "Hard", 25)
    game.menu.restart()
    assert (game.game_mode, game.difficulty, game.wave) == ("Endless", "Hard", 1)


def test_legacy_checkpoint(game):
    data = persistence.capture(game)
    del data["game_mode"]
    assert persistence.restore(game, data)
    assert game.game_mode == "Classic"


def test_survival_records(game):
    game.reset_level(settings.DEFAULT_MAP, "Normal", "Endless")
    game.wave = 16
    game.lives = 0
    game.update(0)
    assert game.screen_state == Screen.RESULT
    records = game.store.read("records")["levels"]
    assert records["level_01.json:Endless"]["waves"] == 15
    assert "level_01.json" not in records


def test_mode_navigation(game):
    game.screen_state = Screen.MAIN
    dict(game.menu.buttons())["New Game"]()
    assert game.screen_state == Screen.MODE
    dict(game.menu.buttons())["Endless"]()
    assert game.screen_state == Screen.LEVELS
    game.menu.choose_map(settings.DEFAULT_MAP)
    dict(game.menu.buttons())["Normal"]()
    assert game.game_mode == "Endless"
