"""Tests for the enemy spawning system."""

import pytest

from simple_tower_defense.entities.enemy import Enemy
from simple_tower_defense.systems.spawner import EnemySpawner


@pytest.fixture
def spawner() -> EnemySpawner:
    """Create an enemy spawner for testing."""

    return EnemySpawner(
        waypoints=[(0, 0), (100, 0)],
        spawn_interval=1.5,
    )


def test_spawner_initialization(
    spawner: EnemySpawner,
) -> None:
    assert not spawner.is_active
    assert spawner.remaining_enemies == 0
    assert spawner.spawn_interval == 1.5


def test_spawner_start(
    spawner: EnemySpawner,
) -> None:
    spawner.start(5)

    assert spawner.is_active
    assert spawner.remaining_enemies == 5


def test_immediate_spawn(
    spawner: EnemySpawner,
) -> None:
    spawner.start(5)

    enemies = spawner.update(0.0)

    assert len(enemies) == 1
    assert isinstance(enemies[0], Enemy)
    assert spawner.remaining_enemies == 4


def test_spawn_interval(
    spawner: EnemySpawner,
) -> None:
    spawner.start(3)
    spawner.update(0.0)

    assert spawner.update(1.0) == []

    enemies = spawner.update(0.5)

    assert len(enemies) == 1
    assert spawner.remaining_enemies == 1


def test_multiple_enemies_spawn(
    spawner: EnemySpawner,
) -> None:
    spawner.start(5)

    enemies = spawner.update(3.0)

    assert len(enemies) == 3
    assert spawner.remaining_enemies == 2


def test_spawner_completion(
    spawner: EnemySpawner,
) -> None:
    spawner.start(2)

    enemies = spawner.update(1.5)

    assert len(enemies) == 2
    assert not spawner.is_active
    assert spawner.remaining_enemies == 0


def test_inactive_spawner(
    spawner: EnemySpawner,
) -> None:
    assert spawner.update(10.0) == []


def test_cannot_restart_active_spawner(
    spawner: EnemySpawner,
) -> None:
    spawner.start(5)
    spawner.start(10)

    assert spawner.remaining_enemies == 5


@pytest.mark.parametrize("enemy_count", [0, -1, -10])
def test_invalid_enemy_count(
    spawner: EnemySpawner,
    enemy_count: int,
) -> None:
    spawner.start(enemy_count)

    assert not spawner.is_active
    assert spawner.remaining_enemies == 0


@pytest.mark.parametrize("interval", [0.0, -1.0])
def test_invalid_spawn_interval(
    interval: float,
) -> None:
    with pytest.raises(ValueError):
        EnemySpawner(
            waypoints=[(0, 0), (100, 0)],
            spawn_interval=interval,
        )


def test_negative_delta_time(
    spawner: EnemySpawner,
) -> None:
    spawner.start(3)
    spawner.update(0.0)

    enemies = spawner.update(-1.0)

    assert enemies == []
    assert spawner.remaining_enemies == 2
