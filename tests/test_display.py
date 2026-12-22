"""Resolution, input, and preference regressions."""

import pygame
import pytest

from simple_tower_defense.game import Game
from simple_tower_defense.ui.display import (
    LOGICAL_SIZE,
    fit_viewport,
    logical_position,
    parse_preferences,
)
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


def test_viewport_native_and_smaller():
    assert fit_viewport(LOGICAL_SIZE) == pygame.Rect(0, 0, *LOGICAL_SIZE)
    assert fit_viewport((960, 540)) == pygame.Rect(0, 0, 960, 540)


def test_viewport_wide_and_tall():
    assert fit_viewport((1920, 720)) == pygame.Rect(320, 0, 1280, 720)
    assert fit_viewport((1280, 900)) == pygame.Rect(0, 90, 1280, 720)


def test_viewport_rejects_zero_size():
    with pytest.raises(ValueError):
        fit_viewport((0, 720))


def test_logical_position_and_letterbox():
    viewport = fit_viewport((1920, 720))
    assert logical_position((320, 0), viewport) == (0, 0)
    assert logical_position((960, 360), viewport) == (640, 360)
    assert logical_position((1599, 719), viewport) == (1279, 719)
    assert logical_position((319, 100), viewport) is None
    assert logical_position((1600, 100), viewport) is None


def test_legacy_and_corrupt_display_preferences():
    assert parse_preferences(None) == (LOGICAL_SIZE, False)
    assert parse_preferences({"master": 80}) == (LOGICAL_SIZE, False)
    assert parse_preferences({"display": {"window_size": [True, 720], "fullscreen": "true"}}) == (
        LOGICAL_SIZE,
        False,
    )
    assert parse_preferences({"display": {"window_size": [960, 540], "fullscreen": True}}) == (
        (960, 540),
        True,
    )


def test_scaled_menu_click_and_ignored_black_bar(game):
    assert game.display.configure((960, 720), False)
    game.screen_state = Screen.MAIN
    rect = next(rect for rect, label, _ in game.menu.layouts() if label == "New Game")
    surface_size = pygame.display.get_surface().get_size()
    window_size = pygame.display.get_window_size()
    viewport = fit_viewport(surface_size)
    # Map a logical button center into an actual window coordinate.
    x = viewport.x + rect.centerx * viewport.width // LOGICAL_SIZE[0]
    y = viewport.y + rect.centery * viewport.height // LOGICAL_SIZE[1]
    pos = x * window_size[0] // surface_size[0], y * window_size[1] // surface_size[1]
    pygame.event.clear()
    pygame.event.post(pygame.event.Event(pygame.MOUSEBUTTONDOWN, button=1, pos=(0, 0)))
    game.handle_events()
    assert game.screen_state == Screen.MAIN
    pygame.event.post(pygame.event.Event(pygame.MOUSEBUTTONDOWN, button=1, pos=pos))
    game.handle_events()
    assert game.screen_state == Screen.MODE


def test_scaled_editor_click(game):
    assert game.display.configure((960, 540), False)
    game.screen_state = Screen.EDITOR
    viewport = fit_viewport(pygame.display.get_surface().get_size())
    size = pygame.display.get_window_size()
    physical = pygame.display.get_surface().get_size()
    x = viewport.x + 20 * viewport.width // LOGICAL_SIZE[0]
    y = viewport.y + 180 * viewport.height // LOGICAL_SIZE[1]
    pos = x * size[0] // physical[0], y * size[1] // physical[1]
    pygame.event.clear()
    pygame.event.post(pygame.event.Event(pygame.MOUSEBUTTONDOWN, button=1, pos=pos))
    game.handle_events()
    assert game.editor.path == [[0, 2]]


def test_render_all_screen_types_and_preserve_canvas(game):
    assert game.display.configure((960, 540), False)
    canvas = game.screen
    for state in (Screen.MAIN, Screen.SETTINGS, Screen.PLAYING, Screen.EDITOR, Screen.STATISTICS):
        if state == Screen.STATISTICS:
            game.statistics_screen.open()
        else:
            game.screen_state = state
        game.render()
        assert game.screen is canvas
        assert canvas.get_size() == LOGICAL_SIZE


def test_settings_buttons_fit_canvas(game):
    game.screen_state = Screen.SETTINGS
    layouts = game.menu.layouts()
    assert any(label.startswith("Display:") for _, label, _ in layouts)
    assert any(label.startswith("Resolution:") for _, label, _ in layouts)
    for index, (rect, _, _) in enumerate(layouts):
        assert game.screen.get_rect().contains(rect)
        assert all(not rect.colliderect(other) for other, _, _ in layouts[:index])


def test_window_preferences_round_trip(game):
    assert game.display.configure((960, 540), False)
    assert game.save_preferences()
    preferences = game.store.read("preferences")
    assert preferences["display"]["window_size"] == [960, 540]
    assert game.display.configure(LOGICAL_SIZE, False)
    assert game.display.restore(preferences)
    assert pygame.display.get_window_size() == (960, 540)
