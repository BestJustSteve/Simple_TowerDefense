"""Phase 9.4 tower-link rules and integrations."""

from types import SimpleNamespace

import pygame
import pytest

from simple_tower_defense import settings
from simple_tower_defense.core import enemy_abilities, persistence, synergies
from simple_tower_defense.core.tower_config import load_tower_configs
from simple_tower_defense.entities.enemy import Enemy
from simple_tower_defense.entities.projectile import Projectile
from simple_tower_defense.game import Game

CONFIGS = load_tower_configs(settings.TOWERS_CONFIG)
COMBINATIONS = [
    ("cannon", "frost", 15, True),
    ("sniper", "frost", 20, True),
    ("lightning", "frost", 10, True),
    ("rapid", "lightning", 15, False),
    ("rapid", "arrow", 10, False),
    ("mortar", "cannon", 15, False),
]


def tower(kind, tile):
    return SimpleNamespace(config=CONFIGS[kind], grid_position=tile)


def enemy(x=100, **kwargs):
    return Enemy([(x, 100), (10000, 100)], **({"health": 500} | kwargs))


@pytest.fixture
def game(monkeypatch):
    monkeypatch.setenv("SDL_VIDEODRIVER", "dummy")
    monkeypatch.setenv("SDL_AUDIODRIVER", "dummy")
    instance = Game()
    try:
        yield instance
    finally:
        pygame.quit()


def build(game, kind, tile):
    game.select_tower_type(kind)
    assert game.purchase_tower(tile)
    return game.placement.towers[tile]


@pytest.mark.parametrize(("receiver", "partner", "percent", "conditional"), COMBINATIONS)
def test_each_combination(receiver, partner, percent, conditional):
    first, second = tower(receiver, (2, 2)), tower(partner, (3, 3))
    board = {item.grid_position: item for item in (first, second)}
    link = synergies.find(first, board)
    assert link == synergies.Synergy(partner, percent, conditional)
    assert synergies.find(second, board) is None
    target = enemy()
    assert link.damage(100, target) == (100 if conditional else 100 + percent)
    target.slow(0.5, 2)
    assert link.damage(100, target) == 100 + percent


@pytest.mark.parametrize(
    ("offset", "linked"),
    [
        ((1, 0), True),
        ((0, -2), True),
        ((2, 0), True),
        ((1, 1), True),
        ((2, 1), False),
        ((2, 2), False),
        ((3, 0), False),
        ((0, 0), False),
    ],
)
def test_radius(offset, linked):
    first = tower("rapid", (4, 4))
    tile = (4 + offset[0], 4 + offset[1])
    second = tower("arrow", tile)
    assert (synergies.find(first, {tile: second}) is not None) is linked


def test_strongest_wins_without_stacking_or_order_dependence():
    first = tower("rapid", (2, 2))
    items = [tower("arrow", (1, 2)), tower("lightning", (2, 1)), tower("lightning", (2, 3)), first]
    for sequence in (items, reversed(items)):
        board = {item.grid_position: item for item in sequence}
        link = synergies.find(first, board)
        assert link.partner == "lightning"
        assert link.damage(100, enemy()) == 115
    del board[(2, 1)]
    del board[(2, 3)]
    assert synergies.find(first, board).percent == 10


def test_no_matching_partner():
    first = tower("cannon", (1, 1))
    board = {(1, 1): first, (1, 2): tower("cannon", (1, 2)), (2, 1): tower("arrow", (2, 1))}
    assert synergies.find(first, board) is None


def test_expired_slow_and_rounding():
    link = synergies.PROFILES["sniper"][0]
    target = enemy()
    target.slow(0.5, 1)
    assert link.damage(26, target) == 31
    target.update(1)
    assert link.damage(26, target) == 26


@pytest.mark.parametrize("kind", ["cannon", "lightning"])
def test_per_target_conditions_for_splash_and_chain(kind):
    targets = [enemy(x) for x in (100, 110, 120)]
    targets[0].slow(0.5, 2)
    targets[2].slow(0.5, 2)
    shot = Projectile((100, 100), targets[0], 100, 100, CONFIGS[kind])
    shot.synergy = synergies.PROFILES[kind][0]
    shot.impact(targets)
    bonus = shot.synergy.percent
    assert [foe.health for foe in targets] == [400 - bonus, 400, 400 - bonus]


def test_slow_is_checked_at_impact_not_launch():
    target = enemy()
    shot = Projectile((0, 100), target, 100, 100, CONFIGS["sniper"])
    shot.synergy = synergies.PROFILES["sniper"][0]
    target.slow(0.5, 2)
    shot.update(1)
    assert target.health == 380


def test_armor_applies_after_synergy_and_actual_damage_is_reported():
    target = enemy(armor=0.5)
    shot = Projectile(target.position, target, 100, 100)
    shot.synergy = synergies.PROFILES["rapid"][0]
    shot.update(0)
    assert target.health == 443
    assert shot.visual_hits[0][1] == 57


def test_shield_and_evasion_still_apply():
    guard = enemy(ability=enemy_abilities.profile_for("guard", 5))
    specter = enemy(ability=enemy_abilities.profile_for("specter", 1))
    specter.take_damage(1)
    specter.take_damage(1)
    shot = Projectile(guard.position, guard, 100, 100)
    shot.synergy = synergies.PROFILES["rapid"][0]
    shield = guard.abilities.shield
    shot.hit(guard)
    shot.hit(specter)
    assert guard.health == 500 - max(0, 115 - shield)
    assert specter.health == 498


def test_live_purchase_sale_and_in_flight_snapshot(game):
    first = build(game, "rapid", (0, 0))
    game.enemies = [enemy(20)]
    game.update_towers(0)
    assert game.projectiles[0].synergy is None
    game.projectiles.clear()
    partner = build(game, "arrow", (1, 0))
    first.cooldown_remaining = 0
    game.update_towers(0)
    shot = next(p for p in game.projectiles if p.config.id == "rapid")
    assert shot.synergy.percent == 10
    game.selected_tower = partner
    game.sell_selected()
    assert synergies.find(first, game.placement.towers) is None
    assert shot.synergy.percent == 10
    game.projectiles.clear()
    first.cooldown_remaining = 0
    game.update_towers(0)
    assert game.projectiles[0].synergy is None


def test_damage_stats_and_kill_reward(game):
    first = build(game, "rapid", (0, 0))
    partner = build(game, "arrow", (1, 0))
    partner.cooldown_remaining = 100
    damage = first.damage * 110 // 100
    game.enemies = [enemy(20, health=damage, reward=17)]
    game.update_towers(0)
    assert game.projectiles[0].synergy
    game.update_projectiles(1)
    assert game.run_statistics["counts"]["damage"] == damage
    assert game.run_statistics["towers"]["rapid"]["damage"] == damage
    assert game.run_statistics["towers"]["arrow"]["damage"] == 0
    old = game.gold
    game.resolve_enemies()
    game.resolve_enemies()
    assert game.gold == old + 17


def test_checkpoint_rebuilds_links_without_new_fields(game):
    build(game, "rapid", (0, 0))
    build(game, "arrow", (1, 0))
    old = persistence.capture(game)
    assert all("synergy" not in item for item in old["towers"])
    assert game.save_checkpoint() and game.continue_game()
    first = game.placement.towers[(0, 0)]
    assert synergies.find(first, game.placement.towers).percent == 10
    assert persistence.capture(game) == old


def test_upgrade_and_specialization_are_base_for_bonus(game):
    game.gold = 10000
    first = build(game, "rapid", (0, 0))
    build(game, "arrow", (1, 0))
    game.selected_tower = first
    game.upgrade_selected()
    game.upgrade_selected()
    assert game.specialize_selected("power")
    link = synergies.find(first, game.placement.towers)
    assert link.damage(first.damage, enemy()) == first.damage * 110 // 100


def test_marker_and_sidebar(game, monkeypatch):
    first = build(game, "rapid", (0, 0))
    partner = build(game, "arrow", (1, 0))
    game.screen.fill((0, 0, 0))
    game.draw_synergy_markers()
    marker = (int(first.position.x) + 13, int(first.position.y) - 13)
    assert game.screen.get_at(marker)[:3] == synergies.LINK_COLOR
    unlinked = (int(partner.position.x) + 13, int(partner.position.y) - 13)
    assert game.screen.get_at(unlinked)[:3] == (0, 0, 0)
    labels = []
    original = game.draw_text

    def record(text, *args, **kwargs):
        labels.append(text)
        original(text, *args, **kwargs)

    monkeypatch.setattr(game, "draw_text", record)
    game.selected_tower = first
    game.draw_sidebar()
    assert "Link: Arrow +10%" in labels
    assert game.small_font.size("Link: Lightning +10% slowed")[0] <= 216
    game.selected_tower = partner
    game.sell_selected()
    game.screen.fill((0, 0, 0))
    game.draw_synergy_markers()
    assert game.screen.get_at(marker)[:3] == (0, 0, 0)


def test_global_freeze_enables_conditional_link(game):
    game.gold = 10000
    build(game, "cannon", (0, 0))
    build(game, "frost", (1, 0))
    target = enemy(20)
    game.enemies = [target]
    game.wave_active = True
    assert game.use_support("freeze")
    link = synergies.find(game.placement.towers[(0, 0)], game.placement.towers)
    assert link.damage(100, target) == 115
