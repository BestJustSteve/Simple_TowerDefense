"""Regression checks for the behavior-preserving Game extraction."""

from unittest.mock import Mock

from simple_tower_defense.game import Game
from simple_tower_defense.systems.combat import CombatMixin
from simple_tower_defense.systems.tower_actions import TowerActionsMixin
from simple_tower_defense.ui.battlefield_renderer import BattlefieldRendererMixin
from simple_tower_defense.ui.menu import Screen


def test_game_api_preserved():
    assert Game.start_wave is CombatMixin.start_wave
    assert Game.update_wave is CombatMixin.update_wave
    assert Game.purchase_tower is TowerActionsMixin.purchase_tower
    assert Game.sell_selected is TowerActionsMixin.sell_selected
    assert Game.render is BattlefieldRendererMixin.render
    assert Game.draw_sidebar is BattlefieldRendererMixin.draw_sidebar


def test_simulation_order():
    game = Game.__new__(Game)
    game.screen_state = Screen.PLAYING
    game.game_over = game.victory = False
    calls = Mock()
    game.effects = calls.effects
    game.support = calls.support
    game.wave_active = True
    game.update_enemies = calls.enemies
    game.update_towers = calls.towers
    game.update_projectiles = calls.projectiles
    game.resolve_enemies = calls.resolve
    game.update_wave = calls.wave
    game.update(0.01)
    assert [c[0] for c in calls.mock_calls] == [
        "effects.update",
        "enemies",
        "towers",
        "projectiles",
        "resolve",
        "support.advance",
        "wave",
    ]


def test_pause_does_not_advance_combat():
    game = Game.__new__(Game)
    game.screen_state = Screen.PAUSED
    game.game_over = game.victory = False
    game.effects = Mock()
    game.update_enemies = Mock()
    game.update(0.05)
    game.effects.update.assert_not_called()
    game.update_enemies.assert_not_called()


def test_wave_label_contract():
    game = Game.__new__(Game)
    game.wave = 3
    game.waves = [None] * 10
    for mode in ("Classic", "Campaign"):
        game.game_mode = mode
        assert game.wave_label() == "3/10"
    game.game_mode = "Endless"
    game.wave = 32
    assert game.wave_label() == "32"
