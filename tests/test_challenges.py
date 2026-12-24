"""Phase 9.5 challenge mechanics, transactions, persistence and menu coverage."""

from copy import deepcopy
from itertools import combinations

import pygame
import pytest

from simple_tower_defense import settings
from simple_tower_defense.core import (
    campaign,
    challenges,
    difficulty,
    endless,
    persistence,
    support,
)
from simple_tower_defense.entities.enemy import Enemy
from simple_tower_defense.game import Game
from simple_tower_defense.ui.menu import Screen


@pytest.fixture
def game(monkeypatch):
    monkeypatch.setenv("SDL_VIDEODRIVER", "dummy")
    monkeypatch.setenv("SDL_AUDIODRIVER", "dummy")
    instance = Game()
    try:
        yield instance
    finally:
        pygame.quit()


def reset(game, *ids, mode="Classic", level="Normal"):
    game.reset_level(settings.DEFAULT_MAP, level, mode, ids)


@pytest.mark.parametrize("bad", [None, "iron", {}, ["unknown"], ["iron", "iron"], [1], [[]]])
def test_invalid_ids(bad):
    with pytest.raises(ValueError):
        challenges.normalize(bad)


def test_all_127_combinations_have_unique_canonical_keys():
    keys = set()
    for size in range(1, len(challenges.MODIFIERS) + 1):
        for ids in combinations(challenges.MODIFIERS, size):
            key = challenges.record_key("level_01.json", "Normal", "Classic", ids)
            assert key == challenges.record_key("level_01.json", "Normal", "Classic", ids[::-1])
            keys.add(key)
    assert len(keys) == 127


@pytest.mark.parametrize(
    "mode,filename", [("Campaign", "level_01.json"), ("Classic", "custom_x.json")]
)
def test_challenges_reject_unsupported_contexts(mode, filename):
    with pytest.raises(ValueError):
        challenges.validate(["iron"], filename, mode)


@pytest.mark.parametrize("level", difficulty.PROFILES)
def test_iron_defense_scales_difficulty_adjusted_lives(game, level):
    reset(game, level=level)
    gold, lives = game.gold, game.lives
    reset(game, "iron", level=level)
    assert game.gold == gold
    assert game.lives == max(1, lives * 3 // 4)


def test_reinforced_enemies_scale_once(game):
    reset(game, level="Hard")
    base = deepcopy(game.enemy_types)
    reset(game, "reinforced", level="Hard")
    assert all(
        stats["health"] == max(1, round(base[key]["health"] * 1.25))
        and stats["speed"] == base[key]["speed"]
        for key, stats in game.enemy_types.items()
    )
    expected = deepcopy(game.enemy_types)
    game.menu.restart()
    assert game.enemy_types == expected


@pytest.mark.parametrize("mode", ["Classic", "Endless"])
def test_relentless_scales_spawns_once(game, mode):
    reset(game, mode=mode, level="Hard")
    game.start_wave()
    before = game.spawner.spawn_interval
    count = game.spawner.remaining_enemies
    reset(game, "relentless", mode=mode, level="Hard")
    game.start_wave()
    assert game.spawner.spawn_interval == pytest.approx(before * 0.8)
    assert game.spawner.remaining_enemies == count


def test_endless_health_uses_challenge_baseline(game):
    reset(game, "reinforced", mode="Endless")
    game.wave = 10
    game.start_wave()
    expected = endless.scale_health(game.enemy_types, 10)
    first = game.spawner.update(0)[0]
    assert first.max_health == expected[first.kind]["health"]


def test_scarcity_reward_and_statistics(game):
    reset(game, "scarcity")
    gold = game.gold
    foe = Enemy([(0, 100), (500, 100)], reward=11)
    foe.take_damage(1000)
    game.enemies = [foe]
    game.resolve_enemies()
    game.resolve_enemies()
    assert game.gold == gold + 8
    assert game.run_statistics["counts"]["earned"] == 8
    game.wave_active = True
    game.update_wave()
    assert game.gold == gold + 8 + 15
    assert game.run_statistics["counts"]["earned"] == 23


def test_scarcity_support_gold_but_not_sale_refund(game):
    reset(game, "scarcity")
    game.select_tower_type("arrow")
    assert game.purchase_tower((0, 0))
    game.selected_tower = game.placement.get_tower((0, 0))
    refund = game.selected_tower.sell_value
    gold = game.gold
    game.sell_selected()
    assert game.gold == gold + refund
    game.wave_active = True
    assert game.use_support("reinforce")
    assert game.gold == gold + refund + support.REINFORCEMENT_GOLD * 3 // 4


def test_arsenal_ui_and_purchase_guards(game):
    reset(game, "arsenal")
    assert {
        key for key in game.tower_configs if game.tower_available(key)
    } == challenges.LIMITED_TOWERS
    game.select_tower_type("rapid")
    assert game.selected_config is None
    game.selected_config = game.tower_configs["rapid"]
    gold = game.gold
    assert not game.purchase_tower((0, 0))
    assert game.gold == gold
    game.select_tower_type("arrow")
    assert game.purchase_tower((0, 0))


def test_specialist_level_limit_and_no_specialization(game):
    reset(game, "specialist")
    game.gold = 10000
    game.select_tower_type("arrow")
    assert game.purchase_tower((0, 0))
    game.selected_tower = game.placement.get_tower((0, 0))
    game.upgrade_selected()
    assert game.selected_tower.level == 2
    gold = game.gold
    game.handle_game_event(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_u))
    assert game.selected_tower.level == 2
    assert game.gold == gold
    assert game.available_upgrade_cost(game.selected_tower) is None
    assert not game.specialization_buttons()
    assert not game.specialize_selected("power")


def test_no_second_chances_does_not_spend_points(game):
    reset(game, "no_repair")
    game.wave_active = True
    game.lives -= 2
    state = game.support.capture()
    assert "Disabled" in game.support_reason("repair")
    assert not game.use_support("repair")
    assert state == game.support.capture()


def test_iron_defense_repair_cap(game):
    reset(game, "iron")
    cap = game.lives
    game.lives -= 1
    game.wave_active = True
    assert game.use_support("repair")
    assert game.lives == cap


def test_combined_modifiers_checkpoint_restart(game):
    ids = tuple(challenges.MODIFIERS)
    reset(game, *ids, mode="Endless", level="Expert")
    game.select_tower_type("arrow")
    assert game.purchase_tower((0, 0))
    assert game.save_checkpoint()
    before = persistence.capture(game)
    reset(game)
    assert game.continue_game()
    assert persistence.capture(game) == before
    assert game.modifiers == ids
    game.menu.restart()
    assert game.modifiers == ids and game.difficulty == "Expert"
    assert game.game_mode == "Endless" and not game.placement.towers


@pytest.mark.parametrize("bad", [None, ["unknown"], ["iron", "iron"], "iron"])
def test_bad_checkpoint_does_not_replace_live_state(game, bad):
    before = deepcopy(persistence.capture(game))
    data = deepcopy(before)
    data["modifiers"] = bad
    assert not persistence.restore(game, data)
    assert persistence.capture(game) == before


@pytest.mark.parametrize("violation", ["life_cap", "level_cap", "arsenal", "campaign"])
def test_checkpoint_rejects_rule_violations(game, violation):
    before = deepcopy(persistence.capture(game))
    data = deepcopy(before)
    if violation == "life_cap":
        data["modifiers"] = ["iron"]
    elif violation == "campaign":
        data["modifiers"] = ["iron"]
        data["game_mode"] = "Campaign"
    else:
        data["modifiers"] = ["arsenal" if violation == "arsenal" else "specialist"]
        data["towers"] = [
            {
                "type": "rapid" if violation == "arsenal" else "arrow",
                "tile": [0, 0],
                "level": 3 if violation == "level_cap" else 1,
            }
        ]
    assert not persistence.restore(game, data)
    assert persistence.capture(game) == before


def test_legacy_checkpoint_without_modifier_field(game):
    before = persistence.capture(game)
    del before["modifiers"]
    reset(game, "iron")
    assert persistence.restore(game, before)
    assert game.modifiers == ()


def test_personal_best_is_separate_and_preserved_by_standard_results(game):
    reset(game, "iron", "scarcity")
    game.victory = True
    game.wave = 10
    game.kills = 100
    assert persistence.record_result(game.store, game)
    records = game.store.read("records")
    best = challenges.best(records, game.current_map.name, "Normal", "Classic", game.modifiers)
    assert best["victory"] and best["waves"] == 10 and best["kills"] == 100
    assert not records.get("levels")
    assert campaign.experience(records) == 0
    reset(game, "scarcity", "iron")
    game.wave = 2
    assert persistence.record_result(game.store, game)
    assert (
        challenges.best(
            game.store.read("records"), game.current_map.name, "Normal", "Classic", game.modifiers
        )
        == best
    )
    reset(game)
    game.victory = True
    game.wave = 10
    assert persistence.record_result(game.store, game)
    records = game.store.read("records")
    assert records["levels"][game.current_map.name]["victory"]
    assert (
        challenges.best(records, game.current_map.name, "Normal", "Classic", ("iron", "scarcity"))
        == best
    )


def test_record_keys_distinguish_mode_difficulty_and_set():
    assert (
        len(
            {
                challenges.record_key("level_01.json", level, mode, ids)
                for level in ("Normal", "Hard")
                for mode in ("Classic", "Endless")
                for ids in (("iron",), ("scarcity",))
            }
        )
        == 8
    )


def test_menu_layout_and_clicks(game):
    game.menu.choose_mode("Classic")
    game.menu.choose_map(settings.DEFAULT_MAP)
    dict(game.menu.buttons())["Challenge modifiers"]()
    assert game.screen_state == Screen.CHALLENGES
    viewport = game.screen.get_rect()
    layouts = game.menu.layouts()
    assert len(layouts) == 10
    for i, (rect, label, _) in enumerate(layouts):
        assert viewport.contains(rect)
        assert game.small_font.size(label)[0] < rect.width
        assert not any(rect.colliderect(other) for other, _, _ in layouts[:i])
    game.menu.start_challenge()
    assert game.screen_state == Screen.CHALLENGES
    for label in ("Iron Defense: OFF", "Resource Scarcity: OFF", "Difficulty: Normal"):
        rect = next(rect for rect, text, _ in game.menu.layouts() if label == text)
        game.menu.handle(pygame.event.Event(pygame.MOUSEBUTTONDOWN, button=1, pos=rect.center))
    game.render()
    assert game.menu.pending_modifiers == ("iron", "scarcity")
    dict(game.menu.buttons())["Start challenge"]()
    assert game.screen_state == Screen.PLAYING and game.difficulty == "Hard"
    assert game.modifiers == ("iron", "scarcity")
    game.screen_state = Screen.PAUSED
    game.render()


def test_menu_escape_and_no_campaign_challenges(game):
    game.menu.choose_mode("Classic")
    game.menu.choose_map(settings.DEFAULT_MAP)
    game.menu.open_challenges()
    game.menu.toggle_modifier("iron")
    game.menu.handle(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_ESCAPE))
    assert game.screen_state == Screen.DIFFICULTY
    game.menu.open_challenges()
    assert game.menu.pending_modifiers == ()
    game.menu.choose_mode("Campaign")
    game.menu.choose_map(settings.DEFAULT_MAP)
    assert "Challenge modifiers" not in dict(game.menu.buttons())
