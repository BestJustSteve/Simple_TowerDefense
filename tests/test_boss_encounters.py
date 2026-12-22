"""Phase 9.2 boss phases, wave integration and HUD coverage."""

import json

import pygame
import pytest

from simple_tower_defense import settings
from simple_tower_defense.core import bosses, custom_waves, difficulty, endless, enemy_abilities
from simple_tower_defense.entities.enemy import Enemy
from simple_tower_defense.entities.projectile import Projectile
from simple_tower_defense.game import Game

TYPES = json.loads(settings.ENEMIES_CONFIG.read_text(encoding="utf-8"))


def make_boss(kind, health=100, **kwargs):
    return Enemy(
        [(0, 100), (10000, 100)],
        kind=kind,
        health=health,
        speed=100,
        ability=enemy_abilities.profile_for(kind, 1),
        **kwargs,
    )


@pytest.mark.parametrize(("damage", "phase", "shield"), [(34, 0, 0), (35, 1, 12), (70, 2, 24)])
def test_aegis_thresholds(damage, phase, shield):
    enemy = make_boss("aegis")
    enemy.take_damage(damage)
    assert enemy.boss_state.phase == phase
    assert enemy.health == 100 - damage
    assert enemy.abilities.shield == shield


def test_aegis_shield_absorbs_after_threshold_hit():
    enemy = make_boss("aegis")
    enemy.take_damage(35)
    projectile = Projectile(enemy.position, enemy, 10, 200)
    projectile.update(0, [enemy])
    assert enemy.health == 65
    assert enemy.abilities.shield == 2
    assert projectile.visual_hits[0][1] == 0
    enemy.take_damage(37)
    assert enemy.health == 30
    assert enemy.abilities.shield == 12
    assert enemy.boss_state.phase == 2


def test_aegis_armor_precedes_phase_check():
    enemy = make_boss("aegis", armor=0.5)
    enemy.take_damage(70)
    assert enemy.health == 65
    assert enemy.abilities.shield == 12


def test_aegis_healing_cannot_reset_or_repeat_shield():
    enemy = make_boss("aegis")
    enemy.take_damage(35)
    enemy.take_damage(12)
    enemy.health = 90
    enemy.take_damage(25)
    assert enemy.boss_state.phase == 1
    assert enemy.abilities.shield == 0


def test_lethal_damage_does_not_grant_shield():
    enemy = make_boss("aegis")
    enemy.take_damage(100)
    assert not enemy.is_alive
    assert enemy.abilities.shield == 0


def test_scaled_and_rounded_shield_independent():
    first, second = make_boss("aegis", 101), make_boss("aegis", 101)
    first.take_damage(36)
    assert first.abilities.shield == 13
    assert second.abilities.shield == 0
    assert second.boss_state.phase == 0


@pytest.mark.parametrize(
    ("damage", "phase", "distance"), [(34, 0, 100), (35, 1, 125), (70, 2, 150)]
)
def test_tempest_movement(damage, phase, distance):
    enemy = make_boss("tempest")
    enemy.take_damage(damage)
    enemy.update(1)
    assert enemy.boss_state.phase == phase
    assert enemy.position.x == pytest.approx(distance)


def test_tempest_preserves_phase_after_healing_and_respects_slow():
    enemy = make_boss("tempest")
    enemy.take_damage(70)
    enemy.health = 100
    enemy.slow(0.5, 1)
    enemy.update(1)
    assert enemy.position.x == pytest.approx(93.75)
    assert enemy.boss_state.phase == 2


@pytest.mark.parametrize(
    ("wave", "expected"),
    [
        (4, ()),
        (5, ("boss",)),
        (10, ("boss",) * 2),
        (15, ("boss", "boss", "aegis")),
        (20, ("boss",) * 3 + ("tempest",)),
        (25, ("boss",) * 4 + ("aegis",)),
        (30, ("boss",) * 3 + ("aegis", "tempest")),
        (endless.MAX_WAVE, ("boss",) * 3 + ("aegis", "tempest")),
    ],
)
def test_deterministic_boss_cadence(wave, expected):
    generated = endless.generate_wave(wave)
    actual = tuple(kind for kind in generated.enemies if kind in bosses.BOSS_KINDS)
    assert actual == expected
    assert len(generated.enemies) <= 157
    assert generated == endless.generate_wave(wave)


def test_hud_selects_closest_living_boss():
    first, second, third = (make_boss(kind) for kind in ("boss", "aegis", "tempest"))
    second.position.x = 200
    third.position.x = 500
    third.reached_exit = True
    assert bosses.active_bosses([first, second, third]) == [second, first]
    second.health = 0
    assert bosses.active_bosses([first, second, third]) == [first]


@pytest.mark.parametrize("kind", ["aegis", "tempest"])
def test_boss_sprite_and_scaling(kind):
    image = pygame.image.load(settings.ASSETS_DIRECTORY / "images" / f"enemy_{kind}.png")
    assert image.get_size() == (32, 32)
    assert image.get_at((0, 0)).a == 0
    assert difficulty.scale_enemies(TYPES, "Hard")[kind]["health"] == round(
        TYPES[kind]["health"] * 1.25
    )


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


@pytest.mark.parametrize(
    ("filename", "kind"), [("level_08.json", "tempest"), ("level_10.json", "aegis")]
)
def test_final_encounters_restore_and_spawn(game, filename, kind):
    game.reset_level(settings.MAPS_DIRECTORY / filename, "Normal", "Classic")
    game.wave = 10
    assert game.save_checkpoint()
    assert game.continue_game()
    game.start_wave()
    game.enemies = game.spawner.update(10000)
    boss = game.enemies[-1]
    assert boss.kind == kind
    assert boss.boss_state.phase == 0
    game.render()


def test_custom_boss_editor_and_checkpoint(game):
    game.editor.path = [[0, 4], [25, 4]]
    editor = game.editor.wave_editor
    editor.begin()
    editor.custom()
    editor.change_kind(-1)
    assert editor.group["enemy"] == "tempest"
    editor.draw()
    editor.add_group()
    editor.change_kind(-2)
    assert editor.group["enemy"] == "aegis"
    editor.draw()
    editor.close(True)
    game.editor.play("Classic")
    assert game.save_checkpoint()
    assert game.continue_game()
    game.start_wave()
    game.enemies = game.spawner.update(10000)
    assert {enemy.kind for enemy in game.enemies} == {"aegis", "tempest"}
    game.render()


def test_example_boss_waves_compile():
    path = settings.PROJECT_ROOT / "examples" / "boss_encounter_waves.json"
    waves = custom_waves.compile_waves(custom_waves.read(path), TYPES)
    assert waves[0].enemies == ("aegis",)
    assert waves[1].enemies == ("tempest",)
    assert waves[2].enemies == bosses.BOSS_KINDS


def test_boss_rewards_and_exit_unchanged(game):
    killed = make_boss("aegis", reward=170)
    escaped = make_boss("tempest", reward=160)
    killed.take_damage(1000)
    escaped.reached_exit = True
    game.enemies = [killed, escaped]
    gold, lives, kills = game.gold, game.lives, game.kills
    game.resolve_enemies()
    assert (game.gold, game.lives, game.kills) == (gold + 170, lives - 1, kills + 1)
    assert not game.enemies
