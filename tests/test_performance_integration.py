"""Preserve combat and rendering behavior with performance optimizations."""

import pygame
import pytest

from simple_tower_defense import settings
from simple_tower_defense.core.spatial import EnemyIndex
from simple_tower_defense.entities.enemy import Enemy
from simple_tower_defense.entities.projectile import Projectile
from simple_tower_defense.entities.tower import Tower
from simple_tower_defense.game import Game
from simple_tower_defense.ui.terrain_cache import TerrainCache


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


def sample_enemies():
    enemies = [
        Enemy([(i * 20, 180 + i % 3 * 40), (1100, 180 + i % 3 * 40)], health=100 + i % 4 * 20)
        for i in range(40)
    ]
    enemies[2].health = 0
    enemies[3].reached_exit = True
    return enemies


@pytest.mark.parametrize("mode", ["First", "Last", "Closest", "Strongest", "Weakest"])
def test_targeting_equivalence(game, mode):
    enemies = sample_enemies()
    tower = Tower((0, 0), (300, 220), game.tower_configs["arrow"])
    tower.targeting = mode
    pool = EnemyIndex(enemies).nearby(tower.position, tower.range)
    assert tower.acquire_target(pool) is tower.acquire_target(enemies)


def test_combat_towers_use_index(game):
    game.enemies = sample_enemies()
    game.placement.towers.clear()
    for i in range(2):
        tower = Tower((i, 0), (200 + 40 * i, 220), game.tower_configs["arrow"])
        game.placement.towers[(i, 0)] = tower
    expected = [tower.acquire_target(game.enemies) for tower in game.placement.towers.values()]
    game.update_towers(0)
    assert [tower.target for tower in game.placement.towers.values()] == expected
    assert len(game.projectiles) == 2


def test_healing_equivalence(game):
    def group():
        enemies = []
        for i in range(40):
            x, y = i * 12, 200
            healer = i in (0, 5)
            enemy = Enemy(
                [(x, y), (1000, y)],
                health=100,
                speed=10,
                heal_rate=15 if healer else 0,
                heal_range=90,
            )
            enemy.health = 50
            enemies.append(enemy)
        return enemies

    game.enemies = group()
    reference = group()
    for enemy in reference:
        enemy.update(0.1)
    for enemy in reference:
        enemy.heal_allies(reference, 0.1)
    game.update_enemies(0.1)
    assert [e.health for e in game.enemies] == [e.health for e in reference]


def test_single_target_projectile_skips_scan(game):
    class NoScan:
        def __iter__(self):
            raise AssertionError("Single-target shot must not scan enemy list.")

    enemy = Enemy([(0, 100), (100, 100)], health=100)
    projectile = Projectile(enemy.position, enemy, 10, 100, game.tower_configs["frost"])
    projectile.update(0, NoScan())
    assert enemy.health == 90
    assert enemy.slow_remaining > 0
    assert projectile.visual_hits[0][1] == 10


@pytest.mark.parametrize("kind", ["cannon", "lightning"])
def test_multi_target_projectiles_unchanged(game, kind):
    enemies = [Enemy([(i * 10, 100), (100, 100)], health=100) for i in range(3)]
    projectile = Projectile(enemies[0].position, enemies[0], 10, 100, game.tower_configs[kind])
    projectile.update(0, enemies)
    assert all(enemy.health == 90 for enemy in enemies)
    assert len(projectile.visual_hits) == 3


def test_terrain_cache_reuses_and_invalidates():
    cache = TerrainCache()
    board = object()
    surface = pygame.Surface((40, 40))
    draws = []

    def draw(target, current):
        draws.append(current)
        target.fill((70, 100, 40))

    cache.draw(surface, board, draw)
    surface.fill((0, 0, 0))
    cache.draw(surface, board, draw)
    assert surface.get_at((5, 5))[:3] == (70, 100, 40)
    assert draws == [board]
    other = object()
    cache.draw(surface, other, draw)
    assert draws == [board, other]
    cache.clear()
    cache.draw(surface, other, draw)
    assert cache.builds == 3


def test_game_cache_and_diagnostics(game):
    game.render()
    builds = game.terrain_cache.builds
    game.render()
    assert game.terrain_cache.builds == builds
    game.handle_game_event(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_F3))
    assert game.performance_enabled
    game.performance.record(1, 2)
    game.render()
    game.handle_game_event(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_F3))
    assert not game.performance_enabled
    assert not game.performance.update_samples
    game.reset_level(settings.DEFAULT_MAP)
    game.render()
    assert game.terrain_cache.builds == builds + 1
