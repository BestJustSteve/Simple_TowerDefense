"""Phase 9.3 support power rules, simulation, input and persistence."""

from copy import deepcopy

import pygame
import pytest

from simple_tower_defense import settings
from simple_tower_defense.core import difficulty, enemy_abilities, persistence, support
from simple_tower_defense.entities.enemy import Enemy
from simple_tower_defense.game import Game
from simple_tower_defense.ui.menu import Screen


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


def enemy(x=200, y=180, **kwargs):
    return Enemy([(x, y), (10000, y)], speed=100, **kwargs)


def active(game, enemies=()):
    game.wave_active = True
    game.enemies = list(enemies)


@pytest.mark.parametrize("key", support.POWERS)
def test_commit_cost_and_cooldown(key):
    state = support.SupportState()
    power = support.POWERS[key]
    assert state.commit(key)
    assert state.points == support.START_POINTS - power.cost
    assert state.cooldowns[key] == power.cooldown
    old = state.capture()
    assert not state.commit(key)
    assert state.capture() == old


def test_recharge_and_timers_are_bounded():
    state = support.SupportState()
    assert state.commit("warp")
    state.advance(1, False)
    assert state.remaining["warp"] == 6
    state.advance(2, True)
    assert state.remaining["warp"] == 4
    assert state.cooldowns["warp"] == 23
    state.finish_wave(True)
    assert state.points == 4
    assert state.remaining["warp"] == 0
    assert state.cooldowns["warp"] == 23
    for _ in range(8):
        state.finish_wave(True)
    assert state.points == support.MAX_POINTS
    state.advance(100, True)
    assert state.cooldowns["warp"] == 0


@pytest.mark.parametrize("key", support.POWERS)
def test_cannot_cast_between_waves(game, key):
    previous = game.support.capture()
    assert not game.use_support(key)
    assert game.support.capture() == previous


def test_failed_meteor_aim_does_not_spend(game):
    active(game, [enemy()])
    before = game.support.capture()
    assert not game.use_support("meteor")
    assert game.support.aiming
    assert not game.use_support("meteor", (1, 1))
    assert not game.use_support("meteor", (900, 600))
    assert game.support.capture() == before
    assert game.support.aiming
    game.handle_game_event(pygame.event.Event(pygame.MOUSEBUTTONDOWN, button=3, pos=(200, 180)))
    assert not game.support.aiming


def test_meteor_hits_only_active_enemies_in_radius(game):
    near = enemy(200, health=200, armor=0.25)
    boundary = enemy(290, health=200)
    outside = enemy(291, health=200)
    escaped = enemy(200, health=200)
    escaped.reached_exit = True
    dead = enemy(200, health=100)
    dead.take_damage(100)
    active(game, [near, boundary, outside, escaped, dead])
    assert game.use_support("meteor", (200, 180))
    assert (near.health, boundary.health, outside.health, escaped.health, dead.health) == (
        110,
        80,
        200,
        200,
        0,
    )
    assert game.run_statistics["counts"]["damage"] == 210
    assert all(stats["damage"] == 0 for stats in game.run_statistics["towers"].values())


def test_meteor_respects_shields_and_evasion(game):
    guard = enemy(200, health=200, ability=enemy_abilities.profile_for("guard", 5))
    specter = enemy(200, health=200, ability=enemy_abilities.profile_for("specter", 1))
    specter.take_damage(1)
    specter.take_damage(1)
    active(game, [guard, specter])
    assert game.use_support("meteor", (200, 180))
    assert guard.health == 120 and guard.abilities.shield == 0
    assert specter.health == 198
    assert game.run_statistics["counts"]["damage"] == 80


def test_meteor_kill_reward_is_resolved_once(game):
    target = enemy(health=100, reward=17)
    active(game, [target])
    old = game.gold
    assert game.use_support("meteor", (200, 180))
    game.resolve_enemies()
    game.resolve_enemies()
    assert game.gold == old + 17
    assert game.kills == 1
    assert game.run_statistics["counts"]["damage"] == 100


def test_freeze_respects_existing_slow_resistance(game):
    regular = enemy()
    tank = enemy(ability=enemy_abilities.profile_for("tank", 6))
    active(game, [regular, tank])
    assert game.use_support("freeze")
    assert regular.slow_factor == pytest.approx(0.15)
    assert tank.slow_factor == pytest.approx(0.575)
    assert regular.slow_remaining == tank.slow_remaining == 2.5
    assert not game.use_support("freeze")


def test_freeze_requires_targets(game):
    active(game)
    assert not game.use_support("freeze")
    assert game.support.points == 4


def test_repair_is_capped_and_refuses_full_lives(game):
    active(game)
    cap = difficulty.resources(game.game_map, game.difficulty)[1]
    assert not game.use_support("repair")
    game.lives = cap - 1
    assert game.use_support("repair")
    assert game.lives == cap
    assert game.support.points == 1


def test_reinforcements_are_a_counted_gold_grant(game):
    active(game)
    old = game.gold
    assert game.use_support("reinforce")
    assert game.gold == old + 60
    assert game.run_statistics["counts"]["earned"] == 60
    assert not game.use_support("reinforce")


def test_overcharge_partial_tick_and_no_permanent_tower_change(game):
    active(game)
    assert not game.use_support("overcharge")
    game.select_tower_type("arrow")
    assert game.purchase_tower((0, 0))
    tower = game.placement.get_tower((0, 0))
    nominal = tower.cooldown
    tower.cooldown_remaining = 1
    assert game.use_support("overcharge")
    game.support.remaining["overcharge"] = 0.2
    game.update_towers(0.4)
    assert tower.cooldown_remaining == pytest.approx(0.5)
    assert tower.cooldown == nominal
    game.support.advance(0.4, True)
    game.update_towers(0.2)
    assert tower.cooldown_remaining == pytest.approx(0.3)


def test_time_warp_applies_to_movement_but_not_slow_timer(game):
    foe = enemy()
    active(game, [foe])
    foe.slow(0.5, 2)
    assert game.use_support("warp")
    game.update_enemies(1)
    assert foe.position.x == pytest.approx(232.5)
    assert foe.slow_remaining == 1


def test_time_warp_applies_to_new_spawns(game):
    game.start_wave()
    assert game.use_support("warp")
    start = game.game_map.get_waypoints()[0]
    game.update_enemies(0.1)
    foe = game.enemies[0]
    assert foe.position.distance_to(start) == pytest.approx(foe.speed * 0.1 * 0.65)


def test_pause_preserves_support_timers(game):
    active(game, [enemy()])
    assert game.use_support("warp")
    game.screen_state = Screen.PAUSED
    game.update(0.5)
    assert game.support.remaining["warp"] == 6
    assert not game.use_support("reinforce")


def test_wave_end_recharges_clears_timed_power_and_saves(game):
    active(game)
    assert game.use_support("warp")
    game.update_wave()
    assert game.wave == 2 and not game.wave_active
    assert game.support.remaining["warp"] == 0
    assert game.support.points == 4
    assert game.continue_game()
    assert game.support.cooldowns["warp"] == 25
    assert game.support.points == 4


def test_victory_does_not_recharge(game):
    game.wave = len(game.waves)
    active(game)
    assert game.use_support("warp")
    game.update_wave()
    assert game.victory
    assert game.support.points == 2
    assert game.support.remaining["warp"] == 0


def test_legacy_checkpoint_gets_initial_pool(game):
    raw = persistence.capture(game)
    del raw["support"]
    game.support.points = 0
    assert persistence.restore(game, raw)
    assert game.support.points == 4
    assert not any(game.support.cooldowns.values())


@pytest.mark.parametrize(
    "bad",
    [
        None,
        {},
        {"points": True, "cooldowns": {}},
        {"points": 7, "cooldowns": {}},
        {"points": 0, "cooldowns": {"meteor": 999}},
    ],
)
def test_invalid_support_payload_does_not_replace_live_game(game, bad):
    raw = persistence.capture(game)
    raw["support"] = bad
    old = persistence.capture(game)
    assert not persistence.restore(game, raw)
    assert persistence.capture(game) == old


def test_invalid_timer_rejected(game):
    raw = deepcopy(persistence.capture(game))
    raw["support"]["cooldowns"]["freeze"] = float("nan")
    assert not persistence.restore(game, raw)
    raw["support"]["cooldowns"]["freeze"] = 19
    assert not persistence.restore(game, raw)


def test_hotkey_and_panel_click_do_not_place_towers(game):
    active(game, [enemy(200, health=300)])
    game.select_tower_type("arrow")
    game.handle_game_event(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_b))
    assert game.support.panel_open and game.selected_config is None
    game.handle_left_click(game.support_buttons()["meteor"].center)
    assert game.support.aiming
    game.handle_left_click((200, 180))
    assert not game.support.aiming
    assert game.support.points == 1
    assert not game.placement.towers
    game.render()
    game.handle_game_event(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_1))
    assert not game.support.panel_open
    assert game.selected_config.id == "arrow"


def test_reset_clears_support_state(game):
    active(game)
    assert game.use_support("warp")
    game.reset_level(settings.DEFAULT_MAP)
    assert game.support.points == 4
    assert game.support.remaining["warp"] == 0
    assert not any(game.support.cooldowns.values())
