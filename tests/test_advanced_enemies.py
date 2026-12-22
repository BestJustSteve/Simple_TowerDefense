"""Phase 9.1: deterministic enemy mechanics, spawns and compatibility."""

import json

import pygame
import pytest

from simple_tower_defense import settings
from simple_tower_defense.core import (
    custom_maps,
    custom_waves,
    difficulty,
    endless,
    enemy_abilities,
)
from simple_tower_defense.core.tower_config import load_tower_configs
from simple_tower_defense.entities.enemy import Enemy
from simple_tower_defense.entities.projectile import Projectile
from simple_tower_defense.game import Game
from simple_tower_defense.ui.sprites import sprite

TYPES = json.loads(settings.ENEMIES_CONFIG.read_text(encoding="utf-8"))


def make_enemy(kind, **kwargs):
    return Enemy(
        [(0, 100), (10000, 100)],
        health=500,
        kind=kind,
        ability=enemy_abilities.profile_for(kind, 1),
        **kwargs,
    )


@pytest.mark.parametrize("damage,expected", [(20, 20), (35, 35), (36, 36), (75, 55), (100, 68)])
def test_bulwark_damage_threshold(damage, expected):
    enemy = make_enemy("bulwark")
    enemy.take_damage(damage)
    assert enemy.health == 500 - expected


def test_bulwark_armor_precedes_resistance():
    enemy = make_enemy("bulwark", armor=0.15)
    enemy.take_damage(100)
    assert enemy.health == 440


def test_specter_evades_every_third_hit():
    enemy = make_enemy("specter")
    for expected in (490, 480, 480, 470, 460, 460):
        enemy.take_damage(10)
        assert enemy.health == expected


def test_specter_cycle_is_independent_and_ignores_nonpositive_damage():
    first, second = make_enemy("specter"), make_enemy("specter")
    first.take_damage(10)
    first.take_damage(0)
    first.take_damage(-10)
    first.take_damage(10)
    assert first.abilities.hit_cycle == 2
    assert second.abilities.hit_cycle == 0
    first.take_damage(10)
    assert first.health == 480
    second.take_damage(10)
    assert second.health == 490


def test_specter_projectile_records_actual_damage():
    enemy = make_enemy("specter")
    for expected in (20, 20, 0):
        projectile = Projectile(enemy.position, enemy, 20, 100)
        projectile.update(0, [enemy])
        assert projectile.visual_hits[0][1] == expected


def test_specter_slow_still_applies():
    enemy = make_enemy("specter")
    enemy.take_damage(10)
    enemy.take_damage(10)
    config = load_tower_configs(settings.TOWERS_CONFIG)["frost"]
    projectile = Projectile(enemy.position, enemy, 15, 350, config)
    projectile.update(0, [enemy])
    assert projectile.visual_hits[0][1] == 0
    assert enemy.slow_factor == config.slow_factor
    assert enemy.slow_remaining == config.slow_duration


@pytest.mark.parametrize("tower", ["cannon", "lightning"])
def test_secondary_hits_respect_specter_evasion(tower):
    target, specter = make_enemy("grunt"), make_enemy("specter")
    specter.position.x += 10
    specter.take_damage(10)
    specter.take_damage(10)
    config = load_tower_configs(settings.TOWERS_CONFIG)[tower]
    projectile = Projectile(target.position, target, 50, 350, config)
    projectile.update(0, [target, specter])
    assert specter.health == 480
    assert projectile.visual_hits[-1][1] == 0


def test_dead_and_escaped_enemies_do_not_consume_hits():
    enemy = make_enemy("specter")
    enemy.take_damage(1000)
    assert not enemy.is_alive
    enemy.take_damage(10)
    assert enemy.abilities.hit_cycle == 1
    escaped = make_enemy("specter")
    escaped.reached_exit = True
    escaped.take_damage(10)
    assert escaped.health == 500
    assert escaped.abilities.hit_cycle == 0


@pytest.mark.parametrize(
    "wave,bulwark,specter", [(10, 0, 0), (11, 1, 0), (13, 3, 0), (14, 4, 1), (1000, 10, 12)]
)
def test_endless_unlock_and_cap(wave, bulwark, specter):
    enemies = endless.generate_wave(wave).enemies
    assert enemies.count("bulwark") == bulwark
    assert enemies.count("specter") == specter
    assert len(enemies) <= 157
    assert enemies == endless.generate_wave(wave).enemies
    if wave <= 10:
        assert enemies.count("guard") == wave - 2


@pytest.mark.parametrize("kind", ["bulwark", "specter"])
def test_new_types_have_artwork_and_difficulty_scaling(kind):
    original = TYPES[kind]
    scaled = difficulty.scale_enemies(TYPES, "Hard")[kind]
    assert scaled["health"] == round(original["health"] * 1.25)
    assert sprite(f"enemy_{kind}", 32).get_size() == (32, 32)
    assert (
        pygame.image.load(settings.ASSETS_DIRECTORY / "images" / f"enemy_{kind}.png")
        .get_at((0, 0))
        .a
        == 0
    )


def test_custom_waves_preserve_order(tmp_path):
    raw = [
        {
            "interval": 0.5,
            "groups": [{"enemy": "bulwark", "count": 2}, {"enemy": "specter", "count": 3}],
        }
    ]
    assert custom_waves.read(custom_waves.export(tmp_path, raw)) == raw
    assert custom_waves.compile_waves(raw, TYPES)[0].enemies == ("bulwark",) * 2 + ("specter",) * 3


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


def test_endless_checkpoint_spawns_both_new_types(game):
    game.reset_level(settings.DEFAULT_MAP, "Normal", "Endless")
    game.wave = 14
    assert game.save_checkpoint()
    assert game.continue_game()
    game.start_wave()
    enemies = game.spawner.update(10000)
    for kind in ("bulwark", "specter"):
        enemy = next(e for e in enemies if e.kind == kind)
        assert enemy.abilities.profile != enemy_abilities.NEUTRAL
        enemy.draw(game.screen)
    assert game.enemy_types == TYPES


def test_custom_map_editor_and_checkpoint(game):
    game.editor.path = [[0, 4], [25, 4]]
    editor = game.editor.wave_editor
    editor.begin()
    editor.custom()
    editor.change_kind(-3)
    assert editor.group["enemy"] == "specter"
    editor.draw()
    editor.add_group()
    editor.change_kind(-4)
    assert editor.group["enemy"] == "bulwark"
    editor.draw()
    editor.close(True)
    game.editor.play("Classic")
    assert game.save_checkpoint()
    assert game.continue_game()
    assert custom_maps.read_map(game.current_map)["waves"][0]["groups"][1]["enemy"] == "bulwark"
    game.start_wave()
    assert {e.kind for e in game.spawner.update(10000)} == {"bulwark", "specter"}


def test_original_finite_waves_contain_no_advanced_types(game):
    for filename in difficulty.LEVELS:
        game.reset_level(settings.MAPS_DIRECTORY / filename, "Normal", "Classic")
        assert all(
            kind not in ("bulwark", "specter") for wave in game.waves for kind in wave.enemies
        )
