"""Phase 8.3: built-in content, navigation, records and progression."""

import json

import pygame
import pytest

from simple_tower_defense import settings
from simple_tower_defense.core import (
    campaign,
    custom_maps,
    difficulty,
    endless,
    persistence,
    statistics,
)
from simple_tower_defense.core.game_map import GameMap
from simple_tower_defense.core.wave_config import load_waves
from simple_tower_defense.game import Game
from simple_tower_defense.ui.menu import Screen

NEW_MAPS = (
    ("level_06.json", "woodlands", 1),
    ("level_07.json", "desert", 2),
    ("level_08.json", "frozen_highlands", 1),
    ("level_09.json", "volcanic_wasteland", 2),
    ("level_10.json", "volcanic_wasteland", 3),
)
ENEMIES = json.loads(settings.ENEMIES_CONFIG.read_text(encoding="utf-8"))


@pytest.fixture
def game(monkeypatch):
    monkeypatch.setenv("SDL_VIDEODRIVER", "dummy")
    monkeypatch.setenv("SDL_AUDIODRIVER", "dummy")
    instance = Game()
    try:
        yield instance
    finally:
        pygame.quit()


def victories(stages, stars=3):
    return {
        "levels": {
            campaign.record_key(stage, "Normal"): {
                "victory": True,
                "stars": stars,
                "waves": 10,
            }
            for stage in stages
        }
    }


@pytest.mark.parametrize(("filename", "theme", "route_count"), NEW_MAPS)
def test_new_battlefield_geometry_and_waves(filename, theme, route_count):
    path = settings.MAPS_DIRECTORY / filename
    raw = json.loads(path.read_text(encoding="utf-8"))
    # The same stricter orthogonal and disjoint-route rules used by custom maps.
    custom_maps.validate(raw)
    board = GameMap(path)
    assert board.name == difficulty.LEVELS[filename]
    assert board.theme.id == theme
    assert len(board.routes) == len(board.spawn_tiles) == len(board.exit_tiles) == route_count
    assert all(not board.is_buildable(tile) for tile in board.path_tiles)
    assert all(board.is_buildable(tile) for tile in ((0, 0), (25, 15)))
    assert difficulty.wave_path(path).name == f"waves_{path.stem}.json"
    waves = load_waves(difficulty.wave_path(path), ENEMIES)
    assert len(waves) == 10
    assert all(len(w.enemies) > 0 and w.interval > 0 for w in waves)
    expected_boss = {"level_08.json": "tempest", "level_10.json": "aegis"}.get(filename, "boss")
    assert waves[-1].enemies[-1] == expected_boss


def test_new_wave_profiles_are_distinct_and_original_mapping_unchanged():
    paths = [settings.MAPS_DIRECTORY / filename for filename, _, _ in NEW_MAPS]
    signatures = {tuple(load_waves(difficulty.wave_path(path), ENEMIES)) for path in paths}
    assert len(signatures) == 5
    for i, filename in enumerate(campaign.ORIGINAL_STAGES, 1):
        path = settings.MAPS_DIRECTORY / filename
        expected = (
            settings.WAVES_CONFIG
            if i <= 2
            else settings.DATA_DIRECTORY / (f"waves_{path.stem}.json")
        )
        assert difficulty.wave_path(path) == expected
    assert len(difficulty.LEVELS) == len(campaign.STAGES) == 10
    assert (
        difficulty.wave_path(settings.MAPS_DIRECTORY / "custom_example.json")
        == settings.WAVES_CONFIG
    )


@pytest.mark.parametrize("mode", ["Classic", "Endless"])
@pytest.mark.parametrize(("filename", "theme", "route_count"), NEW_MAPS)
def test_new_map_checkpoint_and_route_spawning(game, filename, theme, route_count, mode):
    path = settings.MAPS_DIRECTORY / filename
    game.new_run(path, "Normal", mode)
    if mode == "Endless":
        game.wave = 11
    assert game.save_checkpoint()
    game.reset_level(settings.DEFAULT_MAP)
    assert game.continue_game()
    assert game.current_map == path
    assert game.game_mode == mode and game.game_map.theme.id == theme
    game.render()
    expected = endless.generate_wave(11) if mode == "Endless" else game.waves[0]
    game.start_wave()
    spawned = game.spawner.update(10000)
    assert len(spawned) == len(expected.enemies)
    assert [enemy.kind for enemy in spawned] == list(expected.enemies)
    assert len({tuple(enemy.waypoints[0]) for enemy in spawned}) == route_count
    assert [tuple(enemy.waypoints[0]) for enemy in spawned[:route_count]] == [
        tuple(route[0]) for route in game.game_map.get_routes()
    ]


def test_legacy_campaign_completion_unlocks_stage_six_without_losing_rewards(game):
    records = victories(campaign.ORIGINAL_STAGES)
    assert game.store.write("records", records)
    assert campaign.completed_stages(records) == 5
    assert campaign.unlocked_stages(records) == campaign.STAGES[:6]
    assert campaign.experience(records) == 1500 and campaign.player_level(records) == 8
    assert len(campaign.unlocked_towers(records)) == 7
    game.menu.choose_mode("Campaign")
    assert "/10" in game.menu.campaign_summary()
    game.menu.choose_map(settings.MAPS_DIRECTORY / "level_07.json")
    assert game.screen_state == Screen.LEVELS
    game.menu.choose_map(settings.MAPS_DIRECTORY / "level_06.json")
    assert game.screen_state == Screen.DIFFICULTY
    dict(game.menu.buttons())["Normal"]()
    assert game.game_mode == "Campaign" and game.tower_available("mortar")
    assert game.save_checkpoint() and game.continue_game()
    game.wave = len(game.waves)
    game.wave_active = True
    game.update(0)
    assert game.victory
    assert "level_07.json" in campaign.unlocked_stages(game.store.read("records"))


def test_original_achievement_meanings_preserved(game):
    records = victories(campaign.ORIGINAL_STAGES, stars=2)
    records["levels"].update(victories(campaign.STAGES[5:])["levels"])
    assert game.store.write("records", records)
    earned = statistics.refresh(game.store, 0)
    assert "campaign5" in earned
    assert "stars15" not in earned
    data = statistics.load(game.store)
    values = statistics.progress(data, records, 0)
    assert values["stars"] == 25 and values["original_stars"] == 10
    records["levels"].update(victories(campaign.ORIGINAL_STAGES)["levels"])
    assert game.store.write("records", records)
    assert "stars15" in statistics.refresh(game.store, 0)


def test_new_endless_records_qualify_and_custom_records_do_not(game):
    records = {
        "levels": {
            "level_10.json:Hard:Endless": {"waves": 25},
            "custom_example.json:Endless": {"waves": 100},
        }
    }
    assert game.store.write("records", records)
    earned = statistics.refresh(game.store, 0)
    assert {"survive10", "survive25"} <= set(earned)
    assert statistics.progress(statistics.load(game.store), records, 0)["survival"] == 25


@pytest.mark.parametrize("mode", ["Classic", "Endless", "Campaign"])
def test_all_level_buttons_fit_and_can_select_tenth(game, mode):
    assert game.store.write("records", victories(campaign.STAGES[:9]))
    game.menu.choose_mode(mode)
    layouts = game.menu.layouts()
    assert len(layouts) == 11
    for i, (rect, label, _) in enumerate(layouts):
        assert game.screen.get_rect().contains(rect)
        assert game.small_font.size(label)[0] <= rect.width - 6
        assert all(not rect.colliderect(other) for other, _, _ in layouts[:i])
    game.render()
    rect = next(rect for rect, label, _ in layouts if label.startswith("Ember Bastion"))
    game.menu.handle(pygame.event.Event(pygame.MOUSEBUTTONDOWN, button=1, pos=rect.center))
    assert game.screen_state == Screen.DIFFICULTY
    assert game.menu.pending_map.name == "level_10.json"


def test_records_paging_and_mode_change(game, monkeypatch):
    game.menu.go(Screen.RECORDS)
    assert len(game.menu.visible_records()) == 5
    assert game.menu.visible_records()[0][0] == "level_01.json"
    rect = next(rect for rect, label, _ in game.menu.layouts() if label == "Next")
    game.menu.handle(pygame.event.Event(pygame.MOUSEBUTTONDOWN, button=1, pos=rect.center))
    assert game.menu.records_page == 1
    assert game.menu.visible_records()[-1][0] == "level_10.json"
    assert game.store.write("records", {"levels": {"level_10.json:Campaign": {"stars": 3}}})
    game.menu.records_mode = "Campaign"
    drawn = []
    original = game.draw_text

    def capture(text, position, *args, **kwargs):
        drawn.append((text, position))
        original(text, position, *args, **kwargs)

    monkeypatch.setattr(game, "draw_text", capture)
    game.render()
    assert any(text == "Ember Bastion" for text, _ in drawn)
    assert any(text == "Normal: 3/3 stars" for text, _ in drawn)
    assert all(0 <= y <= 700 for _, (_, y) in drawn)
    game.menu.toggle_records_mode()
    assert game.menu.records_page == 1
    game.menu.handle(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_RIGHT))
    assert game.menu.records_page == 0
    game.menu.handle(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_LEFT))
    assert game.menu.records_page == 1
    game.menu.go(Screen.MAIN)
    game.menu.go(Screen.RECORDS)
    assert game.menu.records_page == 0


def test_new_map_record_uses_existing_schema(game):
    game.new_run(settings.MAPS_DIRECTORY / "level_10.json", "Hard", "Classic")
    game.wave = 10
    game.victory = True
    assert persistence.record_result(game.store, game)
    records = game.store.read("records")
    assert records["schema"] == 2
    assert records["levels"]["level_10.json:Hard"]["victory"]
    assert "level_10.json" not in records["levels"]
