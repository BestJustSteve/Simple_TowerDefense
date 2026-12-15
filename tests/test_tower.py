"""Tests for tower targeting and firing."""

import pytest

from simple_tower_defense import settings
from simple_tower_defense.core.tower_config import load_tower_configs
from simple_tower_defense.entities.enemy import Enemy
from simple_tower_defense.entities.tower import Tower


@pytest.fixture
def tower() -> Tower:
    """Create an Arrow Tower for testing."""

    config = load_tower_configs(settings.TOWERS_CONFIG)["arrow"]

    return Tower(
        grid_position=(0, 0),
        position=(0, 0),
        config=config,
    )


def test_tower_range(tower: Tower) -> None:
    near_enemy = Enemy([(50, 0), (500, 0)])
    far_enemy = Enemy([(200, 0), (500, 0)])

    assert tower.is_in_range(near_enemy)
    assert not tower.is_in_range(far_enemy)


def test_tower_prioritizes_leading_enemy(
    tower: Tower,
) -> None:
    waypoints = [(0, 0), (500, 0)]

    first = Enemy(waypoints)
    second = Enemy(waypoints)

    first.update(0.5)
    second.update(1.0)

    assert tower.acquire_target([first, second]) is second


def test_tower_ignores_invalid_targets(
    tower: Tower,
) -> None:
    dead_enemy = Enemy([(50, 0), (500, 0)])
    dead_enemy.take_damage(100)

    escaped_enemy = Enemy([(0, 0), (50, 0)])
    escaped_enemy.update(1.0)

    far_enemy = Enemy([(200, 0), (500, 0)])

    assert tower.acquire_target([dead_enemy, escaped_enemy, far_enemy]) is None


def test_tower_attack_cooldown(
    tower: Tower,
) -> None:
    enemy = Enemy([(50, 0), (500, 0)])

    projectile = tower.update(0.0, [enemy])

    assert projectile is not None
    assert projectile.damage == 25

    assert tower.update(0.4, [enemy]) is None

    next_projectile = tower.update(0.4, [enemy])

    assert next_projectile is not None
