"""Enemy, projectile, wave and checkpoint integration."""

import pygame
import pytest

from simple_tower_defense import settings
from simple_tower_defense.core import enemy_abilities
from simple_tower_defense.entities.enemy import Enemy
from simple_tower_defense.entities.projectile import Projectile
from simple_tower_defense.game import Game


def enemy(kind, wave, **kwargs):
    return Enemy(
        [(0, 100), (10000, 100)],
        kind=kind,
        ability=enemy_abilities.profile_for(kind, wave),
        **kwargs,
    )


def test_shield_after_armor_and_health_damage():
    guard = enemy("guard", 5, health=100, armor=0.20)
    guard.take_damage(25)
    assert guard.abilities.shield == 0
    assert guard.health == 100
    guard.take_damage(25)
    assert guard.health == 80


def test_shield_damage_not_counted_as_hp_damage():
    guard = enemy("guard", 5, health=100)
    projectile = Projectile(guard.position, guard, 10, 200)
    projectile.update(0, [guard])
    assert guard.health == 100
    assert guard.abilities.shield == 10
    assert projectile.visual_hits[0][1] == 0


def test_tank_slow_duration_unchanged():
    tank = enemy("tank", 6, speed=100)
    tank.slow(0.5, 1)
    assert tank.slow_remaining == 1
    tank.update(1)
    assert tank.position.x == pytest.approx(75)
    assert tank.slow_factor == 1


def test_regeneration_integrates_with_enemy_update():
    healer = enemy("healer", 7, health=100, speed=10)
    healer.take_damage(50)
    healer.update(2)
    assert healer.health == 50
    healer.update(1)
    assert healer.health == 52
    healer.take_damage(1000)
    healer.update(5)
    assert not healer.is_alive


def test_enraged_boss_movement():
    boss = enemy("boss", 10, health=100, speed=100)
    boss.take_damage(60)
    boss.update(1)
    assert boss.position.x == pytest.approx(125)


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


def test_endless_wave_integration_and_checkpoint(game):
    game.reset_level(settings.DEFAULT_MAP, "Normal", "Endless")
    game.wave = 10
    assert game.save_checkpoint()
    assert game.continue_game()
    baseline = game.enemy_types["guard"].copy()
    game.start_wave()
    # Drain the configured spawn queue; no movement or combat is needed here.
    spawned = game.spawner.update(10000)
    guard = next(e for e in spawned if e.kind == "guard")
    boss = next(e for e in spawned if e.kind == "boss")
    assert guard.abilities.max_shield > 0
    assert boss.abilities.profile.enrage_speed == 1.25
    assert game.enemy_types["guard"] == baseline
    assert (
        guard.abilities.max_shield
        == enemy_abilities.AbilityState(
            enemy_abilities.profile_for("guard", 10), guard.max_health
        ).max_shield
    )
    for e in (guard, boss):
        e.draw(game.screen)


def test_classic_final_wave_has_enraged_boss_profile(game):
    game.reset_level(settings.DEFAULT_MAP, "Normal", "Classic")
    game.wave = 10
    game.start_wave()
    spawned = game.spawner.update(10000)
    boss = next(e for e in spawned if e.kind == "boss")
    assert boss.abilities.profile.enrage_threshold == 0.40
