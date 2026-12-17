"""Tests for simulation-time visual effects."""

import pygame
import pytest

from simple_tower_defense.entities.enemy import Enemy
from simple_tower_defense.entities.projectile import Projectile
from simple_tower_defense.ui.effects import Effects


def test_effect_expiration():
    effects = Effects()
    effects.add("ring", (0, 0), (255, 255, 255), 0.5, 20)
    effects.update(0.25)
    assert len(effects.items) == 1
    effects.update(0.25)
    assert not effects.items


def test_effect_capacity():
    effects = Effects()
    for _ in range(450):
        effects.add("burst", (0, 0), (255, 255, 255))
    assert len(effects.items) == 400


def test_projectile_records_actual_damage():
    enemy = Enemy([(10, 0), (100, 0)], health=10)
    projectile = Projectile((0, 0), enemy, 25, 100)
    projectile.update(1.0)
    assert projectile.visual_hits[0][1] == 10
    assert not enemy.is_alive


def test_effects_do_not_change_combat():
    enemy = Enemy([(10, 0), (100, 0)])
    projectile = Projectile((0, 0), enemy, 25, 100)
    projectile.update(1.0)
    effects = Effects()
    effects.impact(projectile)
    assert enemy.health == 75
    assert len(effects.items) == 2


def test_cancelled_projectile_has_no_hits():
    enemy = Enemy([(10, 0), (100, 0)])
    projectile = Projectile((0, 0), enemy, 25, 100)
    enemy.take_damage(100)
    projectile.update(1.0)
    assert not projectile.visual_hits


@pytest.mark.parametrize(
    "end_position",
    [
        (100.0, 100.0),
        (100.000000001, 100.0),
        (100.0, 100.000000001),
        (150.0, 100.0),
    ],
)
def test_lightning_arc_rendering(end_position):
    """Lightning arcs must render safely at any tested distance."""
    effects = Effects()

    effects.add(
        "arc",
        position=(100.0, 100.0),
        color=(220, 190, 255),
        duration=0.2,
        end=end_position,
    )

    screen = pygame.Surface((200, 200))

    effects.draw(screen, None)

    assert len(effects.items) == 1
