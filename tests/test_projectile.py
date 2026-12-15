"""Tests for projectile movement and damage."""

import pytest

from simple_tower_defense.entities.enemy import Enemy
from simple_tower_defense.entities.projectile import Projectile


@pytest.fixture
def enemy() -> Enemy:
    """Create an enemy for projectile testing."""

    return Enemy([(100, 0), (500, 0)])


def test_projectile_movement(enemy: Enemy) -> None:
    projectile = Projectile(
        position=(0, 0),
        target=enemy,
        damage=25,
        speed=100.0,
    )

    projectile.update(0.5)

    assert projectile.position.x == pytest.approx(50.0)
    assert projectile.active
    assert enemy.health == 100


def test_projectile_impact(enemy: Enemy) -> None:
    projectile = Projectile(
        position=(0, 0),
        target=enemy,
        damage=25,
        speed=100.0,
    )

    projectile.update(1.0)

    assert enemy.health == 75
    assert not projectile.active


def test_projectile_damages_only_once(
    enemy: Enemy,
) -> None:
    projectile = Projectile(
        position=(0, 0),
        target=enemy,
        damage=25,
        speed=100.0,
    )

    projectile.update(1.0)
    projectile.update(1.0)

    assert enemy.health == 75


def test_projectile_loses_dead_target(
    enemy: Enemy,
) -> None:
    projectile = Projectile(
        position=(0, 0),
        target=enemy,
        damage=25,
        speed=100.0,
    )

    enemy.take_damage(100)
    projectile.update(0.5)

    assert not projectile.active
