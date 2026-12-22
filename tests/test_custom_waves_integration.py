"""Wave editor, custom Classic gameplay and checkpoint regression cases."""

import pygame
import pytest

from simple_tower_defense.core import custom_waves, persistence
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


def setup_map(game):
    game.editor.path = [[0, 3], [25, 3]]
    game.editor.add_route()
    game.editor.path = [[0, 12], [25, 12]]
    game.editor.wave_editor.load(
        [
            {"interval": 0.5, "groups": [{"enemy": "grunt", "count": 2}]},
            {"interval": 1.0, "groups": [{"enemy": "boss", "count": 1}]},
        ]
    )


def test_editor_apply_cancel_and_load(game):
    editor = game.editor
    editor.path = [[0, 3], [25, 3]]
    editor.handle(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_w))
    screen = editor.wave_editor
    assert screen.open
    screen.custom()
    screen.add_group()
    screen.change_kind(1)
    screen.change_count(5)
    screen.move_group(-1)
    screen.add_wave(duplicate=True)
    editor.draw()
    screen.close(True)
    assert len(editor.data()["waves"]) == 2
    assert editor.data()["waves"][0]["groups"][0]["enemy"] == "runner"
    screen.begin()
    screen.default()
    screen.close()
    assert "waves" in editor.data()
    editor.save()
    editor.load()
    assert len(editor.wave_editor.saved) == 2


def test_classic_custom_checkpoint_and_last_wave(game):
    setup_map(game)
    game.editor.play("Classic")
    assert len(game.waves) == 2
    assert game.waves[0].enemies == ("grunt", "grunt")
    assert game.save_checkpoint()
    assert game.continue_game()
    game.start_wave()
    spawned = game.spawner.update(10000)
    assert [enemy.kind for enemy in spawned] == ["grunt", "grunt"]
    assert spawned[0].position.y != spawned[1].position.y
    game.update_wave()
    assert game.wave == 2
    assert game.continue_game()
    assert game.wave == 2
    game.start_wave()
    spawned = game.spawner.update(10000)
    assert [enemy.kind for enemy in spawned] == ["boss"]
    game.update_wave()
    assert game.victory


def test_reject_checkpoint_beyond_custom_wave_count(game):
    setup_map(game)
    game.editor.play("Classic")
    data = persistence.capture(game)
    data["wave"] = 3
    assert not persistence.restore(game, data)
    assert game.wave == 1


def test_endless_custom_map_ignores_embedded_waves(game):
    setup_map(game)
    game.editor.play("Endless")
    assert len(game.waves) == 10
    game.wave = 11
    assert game.save_checkpoint()
    assert game.continue_game()
    assert game.wave == 11


def test_editor_import_export(game):
    screen = game.editor.wave_editor
    screen.begin()
    screen.custom()
    screen.export_file()
    directory = game.editor.directory.parent
    exported = next((directory / "wave_exports").glob("*.json"))
    assert custom_waves.read(exported) == screen.draft
    folder = directory / "wave_imports"
    folder.mkdir()
    (folder / "waves.json").write_bytes(exported.read_bytes())
    screen.default()
    screen.import_file()
    assert screen.draft == [custom_waves.new_wave()]
