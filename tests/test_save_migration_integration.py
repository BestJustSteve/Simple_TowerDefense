"""Headless game integration with version-one and version-two saves."""

import json

import pygame
import pytest

from simple_tower_defense.core import custom_maps, persistence, statistics
from simple_tower_defense.game import Game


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


def put_legacy(game, name, data):
    path = game.store.directory / f"{name}.json"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps({**data, "schema": 1}), encoding="utf-8")
    return path


def test_legacy_checkpoint_restores_and_upgrades(game):
    data = persistence.capture(game)
    for key in ("difficulty", "game_mode", "statistics"):
        data.pop(key, None)
    data["gold"] = 321
    path = put_legacy(game, "checkpoint", data)
    original = path.read_bytes()
    assert game.continue_game()
    assert game.gold == 321
    assert game.game_mode == "Classic"
    assert path.read_bytes() == original
    assert game.save_checkpoint()
    assert json.loads(path.read_text(encoding="utf-8"))["schema"] == 2
    assert game.continue_game()
    assert game.gold == 321


def test_legacy_preferences_roundtrip(game):
    put_legacy(game, "preferences", {"master": 70, "music": 30, "effects": 80, "show_fps": False})
    persistence.load_preferences(game, game.store.read("preferences"))
    assert game.audio.master == 70
    assert not game.show_fps
    assert game.save_preferences()
    assert game.store.status("preferences")[0] == "current"


def test_records_and_statistics_preserved(game):
    run = statistics.new_run()
    statistics.add(run, "kills", 20)
    statistics.finish(game.store, run, True, False, 0)
    saved = statistics.load(game.store)
    put_legacy(game, "statistics", saved)
    put_legacy(game, "records", {"levels": {"level_01.json": {"waves": 10, "victory": True}}})
    assert game.store.migrate("statistics")
    assert game.store.migrate("records")
    assert statistics.load(game.store) == saved
    assert game.store.read("records")["levels"]["level_01.json"]["victory"]
    statistics.finish(game.store, run, True, False, 0)
    assert statistics.load(game.store)["counts"]["kills"] == 20


def test_custom_map_identity_and_checkpoint(game):
    editor = game.editor
    editor.path = [[0, 3], [25, 3]]
    editor.add_route()
    editor.path = [[0, 12], [25, 12]]
    editor.wave_editor.load([{"interval": 1, "groups": [{"enemy": "grunt", "count": 2}]}])
    editor.play("Classic")
    path = game.current_map
    original = path.read_bytes()
    put_legacy(game, "checkpoint", persistence.capture(game))
    assert game.store.migrate("checkpoint")
    assert game.continue_game()
    assert game.current_map == path
    assert len(game.waves) == 1
    assert path.read_bytes() == original
    assert custom_maps.resolve(editor.directory, path.name) == path


def test_unsupported_checkpoint_not_replaced(game):
    path = put_legacy(game, "checkpoint", {})
    path.write_text('{"schema":99}', encoding="utf-8")
    assert not game.continue_game()
    assert not game.save_checkpoint()
    assert json.loads(path.read_text(encoding="utf-8"))["schema"] == 99
