"""Tower specialization economy, stats, input and save regressions."""

import math

import pygame
import pytest

from simple_tower_defense.core import persistence, specializations
from simple_tower_defense.entities.tower import Tower
from simple_tower_defense.game import Game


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


def max_tower(game, kind="arrow"):
    tower = Tower((0, 0), (20, 100), game.tower_configs[kind])
    for _ in range(2):
        assert tower.upgrade(10000)
    return tower


def select_max_tower(game):
    game.gold = 10000
    game.select_tower_type("arrow")
    assert game.purchase_tower((0, 0))
    game.selected_tower = game.placement.get_tower((0, 0))
    game.upgrade_selected()
    game.upgrade_selected()
    assert game.selected_tower.level == 3
    return game.selected_tower


@pytest.mark.parametrize("kind", tuple(specializations.SPECIALIZATIONS))
def test_both_paths_affect_actual_tower_stats(game, kind):
    baseline = max_tower(game, kind)
    for branch in specializations.BRANCHES:
        tower = max_tower(game, kind)
        profile = specializations.lookup(kind, branch)
        cost = math.ceil(tower.config.cost * 0.75)
        assert tower.specialize(branch, cost) == cost
        assert tower.level == 3
        assert tower.damage == math.floor(baseline.damage * profile.damage + 0.5)
        assert tower.range == pytest.approx(baseline.range * profile.range)
        assert tower.cooldown == pytest.approx(baseline.cooldown * profile.cooldown)
        assert tower.sell_value == (baseline.invested + cost) * 70 // 100


def test_specialization_requires_level_three(game):
    tower = Tower((0, 0), (20, 100), game.tower_configs["arrow"])
    assert tower.specialization_cost is None
    assert tower.specialize("power", 10000) == 0
    assert tower.specialization is None


def test_invalid_unaffordable_and_duplicate_choices(game):
    tower = max_tower(game)
    cost = tower.specialization_cost
    invested = tower.invested
    for branch, gold in (("bad", cost), ([], cost), ("power", cost - 1)):
        assert tower.specialize(branch, gold) == 0
        assert tower.invested == invested
    assert tower.specialize("power", cost) == cost
    assert tower.specialize("utility", cost) == 0
    assert tower.specialization == "power"
    assert tower.specialization_cost is None


def test_specialization_economy_and_statistics(game):
    tower = select_max_tower(game)
    before = game.gold
    cost = tower.specialization_cost
    assert game.specialize_selected("utility")
    assert game.gold == before - cost
    assert game.run_statistics["counts"]["upgraded"] == 3
    assert game.run_statistics["towers"]["arrow"]["upgraded"] == 3
    assert game.run_statistics["counts"]["spent"] == tower.invested
    assert not game.specialize_selected("power")
    assert game.gold == before - cost


def test_specialization_buttons_and_mouse(game):
    tower = select_max_tower(game)
    choices = game.specialization_buttons()
    assert len(choices) == 2
    assert not choices[0][0].colliderect(choices[1][0])
    assert all(game.upgrade_button.contains(rect) for rect, _ in choices)
    game.draw_sidebar()
    game.handle_left_click(choices[0][0].center)
    assert tower.specialization == "power"
    assert not game.specialization_buttons()


def test_utility_keyboard_shortcut(game):
    tower = select_max_tower(game)
    game.handle_game_event(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_h))
    assert tower.specialization == "utility"


def test_checkpoint_roundtrip_reconstructs_investment(game):
    tower = select_max_tower(game)
    assert game.specialize_selected("power")
    expected = tower.damage, tower.range, tower.cooldown, tower.invested, tower.sell_value
    gold = game.gold
    data = persistence.capture(game)
    assert data["towers"][0]["specialization"] == "power"
    assert persistence.restore(game, data)
    restored = game.placement.get_tower((0, 0))
    assert restored.specialization == "power"
    assert (
        restored.damage,
        restored.range,
        restored.cooldown,
        restored.invested,
        restored.sell_value,
    ) == expected
    assert game.gold == gold


def test_legacy_checkpoint_has_no_specialization(game):
    select_max_tower(game)
    data = persistence.capture(game)
    data["towers"][0].pop("specialization")
    assert persistence.restore(game, data)
    assert game.placement.get_tower((0, 0)).specialization is None


@pytest.mark.parametrize("branch,level", [("bad", 3), ("power", 2), ([], 3)])
def test_invalid_checkpoint_rejected_without_replacing_state(game, branch, level):
    tower = select_max_tower(game)
    data = persistence.capture(game)
    data["towers"][0]["specialization"] = branch
    data["towers"][0]["level"] = level
    gold = game.gold
    assert not persistence.restore(game, data)
    assert game.placement.get_tower((0, 0)) is tower
    assert game.gold == gold
