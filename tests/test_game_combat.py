"""Integration tests for game combat and economy."""

from collections.abc import Iterator

import pygame
import pytest

from simple_tower_defense.entities.enemy import Enemy
from simple_tower_defense.game import Game


@pytest.fixture
def game(
    monkeypatch: pytest.MonkeyPatch,
) -> Iterator[Game]:
    """Create a game using headless SDL drivers."""

    monkeypatch.setenv("SDL_VIDEODRIVER", "dummy")
    monkeypatch.setenv("SDL_AUDIODRIVER", "dummy")

    instance = Game()

    try:
        yield instance
    finally:
        pygame.quit()


def test_tower_purchase_economy(game: Game) -> None:
    starting_gold = game.gold

    game.select_tower_type("arrow")

    assert game.purchase_tower((0, 0))
    assert game.gold == starting_gold - 50

    assert not game.purchase_tower((0, 0))
    assert not game.purchase_tower((0, 3))

    assert game.gold == starting_gold - 50


def test_enemy_combat_reward(game: Game) -> None:
    game.select_tower_type("arrow")
    assert game.purchase_tower((0, 0))

    enemy = Enemy(
        waypoints=[(20, 140), (500, 140)],
        health=25,
        speed=100.0,
        reward=10,
    )

    game.enemies.append(enemy)

    starting_gold = game.gold

    game.update_towers(0.0)
    game.update_projectiles(1.0)
    game.resolve_enemies()

    assert not enemy.is_alive
    assert game.enemies == []
    assert game.projectiles == []
    assert game.gold == starting_gold + 10

    game.resolve_enemies()

    assert game.gold == starting_gold + 10
