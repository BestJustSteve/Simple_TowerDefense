"""Regression tests for expanded gameplay."""

import json

import pytest

from simple_tower_defense import settings
from simple_tower_defense.core.tower_config import load_tower_configs
from simple_tower_defense.core.wave_config import load_waves
from simple_tower_defense.entities.enemy import Enemy
from simple_tower_defense.entities.projectile import Projectile
from simple_tower_defense.entities.tower import Tower
from simple_tower_defense.systems.spawner import EnemySpawner


def enemy_at(x=0, **kwargs):
    return Enemy([(x, 0), (1000, 0)], **kwargs)


def test_tower_types():
    assert len(load_tower_configs(settings.TOWERS_CONFIG)) == 7


def test_upgrade_and_refund():
    config = load_tower_configs(settings.TOWERS_CONFIG)["arrow"]
    tower = Tower((0, 0), (0, 0), config)
    assert tower.upgrade(37) == 0
    assert tower.upgrade(38) == 38
    assert tower.damage == 38
    assert tower.upgrade(50) == 50
    assert tower.damage == 50
    assert tower.upgrade(999) == 0
    assert tower.sell_value == 96


def test_armor():
    enemy = enemy_at(armor=0.25)
    enemy.take_damage(40)
    assert enemy.health == 70


def test_slow_expires():
    enemy = enemy_at()
    enemy.slow(0.5, 1)
    enemy.update(2)
    assert enemy.position.x == pytest.approx(150)
    assert enemy.slow_factor == 1


def test_healer():
    healer = enemy_at(heal_rate=15, heal_range=90)
    ally = enemy_at(30)
    ally.take_damage(40)
    healer.heal_allies([healer, ally], 1)
    assert ally.health == 75


def test_splash_damage():
    config = load_tower_configs(settings.TOWERS_CONFIG)["cannon"]
    target, near, far = enemy_at(), enemy_at(30), enemy_at(100)
    projectile = Projectile((0, 0), target, 45, 280, config)
    projectile.update(0, [target, near, far])
    assert (target.health, near.health, far.health) == (55, 55, 100)


def test_chain_damage():
    config = load_tower_configs(settings.TOWERS_CONFIG)["lightning"]
    enemies = [enemy_at(x) for x in (0, 50, 100, 150)]
    projectile = Projectile((0, 0), enemies[0], 35, 500, config)
    projectile.update(0, enemies)
    assert [enemy.health for enemy in enemies] == [65, 65, 65, 100]


def test_frost_impact():
    config = load_tower_configs(settings.TOWERS_CONFIG)["frost"]
    target = enemy_at()
    Projectile((0, 0), target, 15, 350, config).update(0, [target])
    assert target.slow_factor == 0.55
    assert target.slow_remaining == 2


def test_configured_waves():
    types = json.loads(settings.ENEMIES_CONFIG.read_text(encoding="utf-8"))
    waves = load_waves(settings.WAVES_CONFIG, types)
    assert len(waves) == 10
    assert len(waves[0].enemies) == 5
    assert waves[-1].enemies[-1] == "boss"
    spawner = EnemySpawner([(0, 0), (1000, 0)])
    spawner.start_wave(waves[0], types)
    assert len(spawner.update(0)) == 1
    assert spawner.remaining_enemies == 4
