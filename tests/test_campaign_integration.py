"""Headless campaign integration tests; player storage is isolated."""

import pygame
import pytest

from simple_tower_defense import settings
from simple_tower_defense.core import campaign, persistence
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


def test_campaign_locks_and_other_modes(game):
    game.new_run(settings.DEFAULT_MAP, "Normal", "Campaign")
    game.select_tower_type("mortar")
    assert game.selected_config is None
    game.select_tower_type("arrow")
    assert game.selected_config.id == "arrow"
    for mode in ("Classic", "Endless"):
        game.reset_level(settings.DEFAULT_MAP, "Normal", mode)
        assert game.tower_available("mortar")


def test_campaign_victory_unlocks_next_stage(game):
    game.new_run(settings.DEFAULT_MAP, "Normal", "Campaign")
    game.wave = 10
    game.wave_active = True
    game.update(0)
    assert game.victory and game.screen_state == Screen.RESULT
    records = game.store.read("records")
    assert campaign.stage_stars(records, campaign.STAGES[0]) == 3
    assert campaign.completed_stages(records) == 1
    game.new_run(settings.MAPS_DIRECTORY / campaign.STAGES[1], "Normal", "Campaign")
    assert game.current_map.name == campaign.STAGES[1]
    assert game.tower_available("rapid")


def test_locked_stage_and_checkpoint_rejected(game):
    game.new_run(settings.DEFAULT_MAP, "Normal", "Campaign")
    assert game.new_run(settings.MAPS_DIRECTORY / campaign.STAGES[1], "Normal", "Campaign") is False
    data = persistence.capture(game)
    data["map"] = campaign.STAGES[1]
    assert not persistence.restore(game, data)
    data["map"] = campaign.STAGES[0]
    data["towers"] = [{"type": "mortar", "tile": [0, 0], "level": 1}]
    assert not persistence.restore(game, data)
    assert game.current_map == settings.DEFAULT_MAP


def test_campaign_menu_and_checkpoint(game):
    game.screen_state = Screen.MAIN
    dict(game.menu.buttons())["New Game"]()
    dict(game.menu.buttons())["Campaign"]()
    assert game.screen_state == Screen.LEVELS
    game.menu.choose_map(settings.MAPS_DIRECTORY / campaign.STAGES[1])
    assert game.screen_state == Screen.LEVELS
    game.menu.choose_map(settings.DEFAULT_MAP)
    dict(game.menu.buttons())["Normal"]()
    assert game.game_mode == "Campaign"
    assert game.save_checkpoint()
    game.reset_level(settings.DEFAULT_MAP)
    assert game.continue_game()
    assert game.game_mode == "Campaign"
    assert not game.tower_available("mortar")


def test_campaign_record_never_loses_stars(game):
    game.new_run(settings.DEFAULT_MAP, "Normal", "Campaign")
    game.wave = 10
    game.victory = True
    assert persistence.record_result(game.store, game)
    game.lives = 1
    assert persistence.record_result(game.store, game)
    game.victory = False
    game.lives = 0
    assert persistence.record_result(game.store, game)
    assert campaign.experience(game.store.read("records")) == 300
