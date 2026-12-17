"""Headless statistics integration; no real player data is modified."""

import pygame
import pytest

from simple_tower_defense import settings
from simple_tower_defense.core import persistence, statistics
from simple_tower_defense.entities.enemy import Enemy
from simple_tower_defense.entities.projectile import Projectile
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


def test_economy_checkpoint(game):
    game.select_tower_type("arrow")
    assert game.purchase_tower((0, 0))
    game.selected_tower = game.placement.get_tower((0, 0))
    game.upgrade_selected()
    refund = game.selected_tower.sell_value
    game.sell_selected()
    snapshot = statistics.restore_run(game.run_statistics)
    assert snapshot["counts"]["spent"] == 88
    assert snapshot["counts"]["earned"] == refund
    assert snapshot["towers"]["arrow"]["built"] == 1
    assert snapshot["towers"]["arrow"]["upgraded"] == 1
    assert snapshot["towers"]["arrow"]["sold"] == 1
    assert game.save_checkpoint() and game.continue_game()
    assert game.run_statistics == snapshot


def test_actual_damage_and_kill(game):
    enemy = Enemy([(10, 0), (100, 0)], health=10)
    config = game.tower_configs["arrow"]
    projectile = Projectile((0, 0), enemy, 25, 100, config)
    game.enemies = [enemy]
    game.projectiles = [projectile]
    game.update_projectiles(1.0)
    game.resolve_enemies()
    assert game.run_statistics["counts"]["damage"] == 10
    assert game.run_statistics["towers"]["arrow"]["damage"] == 10
    assert game.run_statistics["counts"]["kills"] == 1


def test_completed_wave_and_result(game):
    game.wave_active = True
    game.update_wave()
    assert game.run_statistics["counts"]["waves"] == 1
    assert game.run_statistics["counts"]["earned"] == 20
    game.lives = 0
    game.update(0)
    assert game.screen_state == Screen.RESULT
    data = statistics.load(game.store)
    assert data["counts"]["runs"] == 1 and data["counts"]["defeats"] == 1
    assert data["counts"]["waves"] == 1
    assert game.finish_statistics()
    assert statistics.load(game.store)["counts"]["runs"] == 1


def test_legacy_checkpoint_has_fresh_counters(game):
    checkpoint = persistence.capture(game)
    checkpoint.pop("statistics")
    checkpoint["kills"] = 12
    assert persistence.restore(game, checkpoint)
    assert game.kills == 12
    assert game.run_statistics["counts"]["kills"] == 0


def test_dashboard_and_creator_achievement(game):
    game.editor.path = [[0, 4], [25, 4]]
    game.editor.save()
    assert "creator" in statistics.load(game.store)["unlocked"]
    game.screen_state = Screen.MAIN
    dict(game.menu.buttons())["Statistics / Achievements"]()
    assert game.screen_state == Screen.STATISTICS
    game.render()
    game.statistics_screen.move(1)
    game.render()
    game.statistics_screen.handle(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_ESCAPE))
    assert game.screen_state == Screen.MAIN
    game.reset_level(settings.DEFAULT_MAP)
