"""Gameplay, spawning, rendering, editor and checkpoint integration."""

import pygame
import pytest

from simple_tower_defense.entities.enemy import Enemy
from simple_tower_defense.entities.tower import Tower
from simple_tower_defense.game import Game
from simple_tower_defense.systems.spawner import EnemySpawner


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


def two_routes(game, mode="Classic"):
    game.editor.path = [[0, 3], [25, 3]]
    game.editor.add_route()
    game.editor.path = [[0, 12], [25, 12]]
    game.editor.play(mode)


@pytest.mark.parametrize("mode", ["Classic", "Endless"])
def test_multi_route_checkpoint_and_spawning(game, mode):
    two_routes(game, mode)
    assert len(game.game_map.get_routes()) == 2
    game.select_tower_type("arrow")
    assert not game.purchase_tower((10, 3))
    assert not game.purchase_tower((10, 12))
    assert game.purchase_tower((0, 0))
    assert game.save_checkpoint()
    assert game.continue_game()
    assert len(game.game_map.get_routes()) == 2
    assert game.placement.get_tower((0, 0)) is not None
    game.start_wave()
    enemies = game.spawner.update(10000)
    assert len(enemies) >= 2
    waypoints = game.game_map.get_routes()
    for i, enemy in enumerate(enemies):
        assert enemy.position == pygame.Vector2(waypoints[i % 2][0])
        enemy.update(0.1)
        assert enemy.position.y == pygame.Vector2(waypoints[i % 2][0]).y
        enemy.draw(game.screen)
    game.render()


def test_spawn_rotation_resets_between_waves():
    spawner = EnemySpawner([(0, 0), (100, 0)])
    spawner.set_routes([[(0, 0), (100, 0)], [(0, 40), (100, 40)]])
    for _ in range(2):
        spawner.start(3)
        assert [e.position.y for e in spawner.update(100)] == [0, 40, 0]


def test_remaining_distance_and_priority():
    long_route = Enemy([(0, 0), (100, 0), (100, 100), (200, 100)], speed=100)
    short_route = Enemy([(0, 40), (200, 40)], speed=100)
    long_route.update(1.2)
    assert long_route.waypoint_index == 2
    assert long_route.remaining_distance == pytest.approx(180)
    short_route.update(0.5)
    assert short_route.remaining_distance == pytest.approx(150)
    assert Tower.target_priority(short_route) > Tower.target_priority(long_route)
    short_route.update(2)
    assert short_route.remaining_distance == 0


def test_editor_keyboard_and_saved_routes(game):
    editor = game.editor
    editor.path = [[0, 3], [25, 3]]
    editor.handle(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_n))
    editor.path = [[0, 12], [25, 12]]
    editor.handle(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_TAB))
    assert editor.path == [[0, 3], [25, 3]]
    editor.save()
    editor.load()
    assert len(editor.routes) == 2
    editor.draw()
    editor.handle(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_TAB))
    editor.handle(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_DELETE))
    assert editor.routes == [[[0, 3], [25, 3]]]
