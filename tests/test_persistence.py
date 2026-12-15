"""Checkpoint storage and restoration tests."""

import pygame
import pytest

from simple_tower_defense.core import persistence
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


def test_store_round_trip(tmp_path):
    store = persistence.Store(tmp_path)
    assert store.write("checkpoint", {"gold": 42})
    assert store.read("checkpoint") == {"schema": 1, "gold": 42}


def test_corrupt_json(tmp_path):
    (tmp_path / "checkpoint.json").write_text("{", encoding="utf-8")
    assert persistence.Store(tmp_path).read("checkpoint") is None


def test_unknown_schema(tmp_path):
    (tmp_path / "checkpoint.json").write_text('{"schema": 99}', encoding="utf-8")
    assert persistence.Store(tmp_path).read("checkpoint") is None


def test_failed_write_preserves_checkpoint(tmp_path):
    store = persistence.Store(tmp_path)
    assert store.write("checkpoint", {"gold": 42})
    assert not store.write("checkpoint", {"gold": float("nan")})
    assert store.read("checkpoint")["gold"] == 42


def test_checkpoint_restores_tower_and_economy(game):
    game.select_tower_type("arrow")
    assert game.purchase_tower((0, 0))
    game.clear_selection()
    game.selected_tower = game.placement.get_tower((0, 0))
    game.upgrade_selected()
    gold = game.gold
    game.wave = 3
    game.kills = 8
    assert game.save_checkpoint()
    game.reset_level(game.current_map)
    assert game.continue_game()
    tower = game.placement.get_tower((0, 0))
    assert tower.level == 2
    assert tower.invested == 88
    assert (game.gold, game.wave, game.kills) == (gold, 3, 8)


def test_active_wave_cannot_overwrite_save(game):
    assert game.save_checkpoint()
    game.start_wave()
    assert not game.save_checkpoint()
    assert game.store.read("checkpoint")["wave"] == 1


def test_invalid_tile_does_not_reset_game(game):
    data = persistence.capture(game)
    data["towers"] = [{"type": "arrow", "tile": [0, 3], "level": 1}]
    game.gold = 123
    assert not persistence.restore(game, data)
    assert game.gold == 123


def test_preferences_round_trip(game):
    game.audio.master = 30
    game.audio.muted = True
    game.show_fps = False
    assert game.save_preferences()
    game.audio.master = 80
    persistence.load_preferences(game, game.store.read("preferences"))
    assert game.audio.master == 30
    assert game.audio.muted and not game.show_fps


def test_records_keep_best_result(game):
    game.victory = True
    game.wave = 10
    game.kills = 30
    assert persistence.record_result(game.store, game)
    game.victory = False
    game.wave = 2
    game.kills = 1
    assert persistence.record_result(game.store, game)
    record = game.store.read("records")["levels"][game.current_map.name]
    assert record["victory"] and record["waves"] == 10 and record["kills"] == 30
