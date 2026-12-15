"""Tests for enemy movement and health."""

import pytest

from simple_tower_defense.entities.enemy import Enemy


def test_enemy_initialization() -> None:
    enemy = Enemy([(0, 0), (100, 0)])

    assert enemy.health == 100
    assert enemy.is_alive
    assert not enemy.reached_exit


def test_enemy_movement() -> None:
    enemy = Enemy(
        [(0, 0), (100, 0)],
        speed=100.0,
    )

    enemy.update(0.5)

    assert enemy.position.x == pytest.approx(50.0)


def test_enemy_reaches_exit() -> None:
    enemy = Enemy(
        [(0, 0), (100, 0)],
        speed=100.0,
    )

    enemy.update(1.0)

    assert enemy.reached_exit


def test_enemy_turns_corner() -> None:
    enemy = Enemy(
        [(0, 0), (100, 0), (100, 100)],
        speed=100.0,
    )

    enemy.update(1.5)

    assert enemy.position.x == pytest.approx(100.0)
    assert enemy.position.y == pytest.approx(50.0)


def test_enemy_takes_damage() -> None:
    enemy = Enemy([(0, 0), (100, 0)])

    enemy.take_damage(25)

    assert enemy.health == 75
    assert enemy.is_alive


def test_enemy_death() -> None:
    enemy = Enemy([(0, 0), (100, 0)])

    enemy.take_damage(150)

    assert enemy.health == 0
    assert not enemy.is_alive


def test_dead_enemy_does_not_move() -> None:
    enemy = Enemy([(0, 0), (100, 0)])

    enemy.take_damage(100)
    enemy.update(1.0)

    assert enemy.position.x == 0
