"""Headless custom editor integration tests."""

import pygame
import pytest

from simple_tower_defense.core import persistence
from simple_tower_defense.game import Game
from simple_tower_defense.ui.menu import Screen


@pytest.fixture
def game(monkeypatch, tmp_path):
    monkeypatch.setenv("SDL_VIDEODRIVER", "dummy")
    monkeypatch.setenv("SDL_AUDIODRIVER", "dummy")
    monkeypatch.setenv("SIMPLE_TOWER_DEFENSE_SAVE_DIR", str(tmp_path))
    instance = Game()
    try:
        yield instance
    finally:
        pygame.quit()


@pytest.mark.parametrize("mode", ["Classic", "Endless"])
def test_custom_checkpoint(game, mode):
    game.editor.path = [[0, 2], [25, 2]]
    game.editor.play(mode)
    path = game.current_map
    assert path.name.startswith("custom_")
    assert game.game_mode == mode
    assert game.save_checkpoint()
    assert game.continue_game()
    assert game.current_map == path
    assert game.game_mode == mode
    game.start_wave()
    assert game.spawner.is_active


def test_editor_navigation(game):
    game.menu.go(Screen.MAIN)
    action = dict(game.menu.buttons())["Map Editor"]
    action()
    assert game.screen_state == Screen.EDITOR
    for x in (20, 1020):
        game.editor.handle(pygame.event.Event(pygame.MOUSEBUTTONDOWN, button=1, pos=(x, 180)))
    assert game.editor.path == [[0, 2], [25, 2]]
    game.render()


def test_campaign_rejects_custom_checkpoint(game):
    game.editor.path = [[0, 2], [25, 2]]
    game.editor.play("Classic")
    data = persistence.capture(game)
    data["game_mode"] = "Campaign"
    assert not persistence.restore(game, data)
