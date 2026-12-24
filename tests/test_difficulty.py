"""Difficulty, targeting, and checkpoint regression tests."""

import pygame
import pytest

from simple_tower_defense import settings
from simple_tower_defense.core import difficulty, persistence
from simple_tower_defense.entities.enemy import Enemy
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


def test_easy_resources(game):
    game.reset_level(settings.DEFAULT_MAP, "Easy")
    assert (game.gold, game.lives) == (350, 25)
    assert game.enemy_types["grunt"]["health"] == 75


def test_expert_resources(game):
    game.reset_level(settings.DEFAULT_MAP, "Expert")
    assert (game.gold, game.lives) == (200, 10)
    assert game.enemy_types["grunt"]["speed"] == 120


@pytest.mark.parametrize("filename", ["level_03.json", "level_04.json"])
def test_new_maps(game, filename):
    game.reset_level(settings.MAPS_DIRECTORY / filename)
    assert len(game.waves) == 10
    assert len(game.waves[2].enemies) > 13


def test_wave_bonus(game):
    game.wave_active = True
    game.update_wave()
    assert (game.wave, game.gold) == (2, 270)
    assert game.store.read("checkpoint")["gold"] == 270


def test_targeting_modes(game):
    game.select_tower_type("arrow")
    assert game.purchase_tower((0, 0))
    tower = game.placement.get_tower((0, 0))
    path = [(20, 100), (500, 100)]
    first = Enemy(path, health=100)
    last = Enemy(path, health=200)
    first.update(0.5)
    assert tower.acquire_target([first, last]) is first
    for mode, target in [
        ("Last", last),
        ("Closest", last),
        ("Strongest", last),
        ("Weakest", first),
        ("First", first),
    ]:
        tower.cycle_targeting()
        assert tower.targeting == mode
        assert tower.acquire_target([first, last]) is target


def test_checkpoint_difficulty_and_targeting(game):
    game.reset_level(settings.DEFAULT_MAP, "Easy")
    game.select_tower_type("arrow")
    assert game.purchase_tower((0, 0))
    game.placement.get_tower((0, 0)).cycle_targeting()
    data = persistence.capture(game)
    game.reset_level(settings.DEFAULT_MAP)
    assert persistence.restore(game, data)
    assert game.difficulty == "Easy"
    assert game.lives == 25
    assert game.placement.get_tower((0, 0)).targeting == "Last"


def test_legacy_checkpoint(game):
    data = persistence.capture(game)
    del data["difficulty"]
    assert persistence.restore(game, data)
    assert game.difficulty == "Normal"


def test_records_separate_difficulties(game):
    game.reset_level(settings.DEFAULT_MAP, "Hard")
    game.victory = True
    game.wave = 10
    assert persistence.record_result(game.store, game)
    records = game.store.read("records")["levels"]
    assert records["level_01.json:Hard"]["victory"]
    assert "level_01.json" not in records


def test_difficulty_menu(game):
    game.menu.choose_map(settings.DEFAULT_MAP)
    assert game.screen_state == Screen.DIFFICULTY
    assert [label for label, _ in game.menu.buttons()] == [
        *difficulty.PROFILES,
        "Challenge modifiers",
        "Back",
    ]
