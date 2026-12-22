"""Phase 8.5: interactive theming, partial route preview and immutable saves."""

import pygame
import pytest

from simple_tower_defense import settings
from simple_tower_defense.core import custom_maps, themes
from simple_tower_defense.game import Game
from simple_tower_defense.ui.editor_preview import DraftBoard, draft_tiles, waypoint_error
from simple_tower_defense.ui.environment import Environment
from simple_tower_defense.ui.sprites import draw_terrain


@pytest.fixture
def game(monkeypatch):
    monkeypatch.setenv("SDL_VIDEODRIVER", "dummy")
    monkeypatch.setenv("SDL_AUDIODRIVER", "dummy")
    instance = Game()
    try:
        yield instance
    finally:
        pygame.quit()


def click(editor, pos):
    editor.handle(pygame.event.Event(pygame.MOUSEBUTTONDOWN, button=1, pos=pos))


def key(editor, value):
    editor.handle(pygame.event.Event(pygame.KEYDOWN, key=value))


def tile_click(editor, x, y):
    click(editor, (x * 40 + 20, settings.HUD_HEIGHT + y * 40 + 20))


@pytest.mark.parametrize("theme_id", themes.THEMES)
def test_preview_matches_gameplay(game, theme_id):
    editor = game.editor
    editor.theme = themes.resolve(theme_id)
    editor.routes = [[[0, 3], [10, 3], [10, 5], [25, 5]], [[0, 12], [25, 12]]]
    editor.draw()
    assert editor.preview.board.theme == editor.theme
    assert editor.preview.environment.decorations
    preview = editor.preview.surface.copy()
    layout = editor.preview.environment.decorations
    editor.play("Classic")
    assert game.environment.decorations == layout
    frame = pygame.Surface(game.screen.get_size())
    draw_terrain(frame, game.game_map)
    Environment(game.game_map).draw(frame, ())
    expected = frame.subsurface((0, settings.HUD_HEIGHT, settings.MAP_WIDTH, settings.MAP_HEIGHT))
    assert pygame.image.tobytes(preview, "RGB") == pygame.image.tobytes(expected, "RGB")


@pytest.mark.parametrize(
    "paths", [[[]], [[[0, 2]]], [[[0, 2], [8, 2]], []], [[], [[0, 9], [25, 9]]]]
)
def test_incomplete_draft_preview(game, paths):
    editor = game.editor
    editor.routes = paths
    before = editor.data()
    editor.draw()
    assert editor.preview.surface.get_size() == (settings.MAP_WIDTH, settings.MAP_HEIGHT)
    assert editor.preview.board.path_tiles == set().union(*(draft_tiles(p) for p in paths))
    assert not editor.route_ready()
    assert editor.data() == before
    assert not editor.directory.exists()


def test_theme_button_and_keyboard_cycle(game):
    editor = game.editor
    expected = tuple(themes.THEMES)
    for identifier in (*expected[1:], expected[0]):
        rect = next(rect for rect, label, _ in editor.buttons() if label.startswith("Theme:"))
        click(editor, rect.center)
        assert editor.theme.id == identifier
    key(editor, pygame.K_t)
    assert editor.theme.id == expected[1]
    assert editor.path == []


def test_grid_toggle_does_not_change_map_data(game):
    editor = game.editor
    editor.path = [[0, 3], [25, 3]]
    before = editor.data()
    editor.draw()
    assert editor.preview.environment is not None
    key(editor, pygame.K_v)
    editor.draw()
    assert editor.preview.environment is None
    rect = next(rect for rect, label, _ in editor.buttons() if label.startswith("View:"))
    click(editor, rect.center)
    editor.draw()
    assert editor.preview.environment is not None
    assert editor.data() == before


def test_preview_cache_rebuilds_only_for_visual_changes(game):
    editor = game.editor
    editor.draw()
    first = editor.preview.surface
    editor.draw()
    editor.name = "Different name"
    editor.gold = 600
    editor.draw()
    assert editor.preview.surface is first
    assert editor.preview.builds == 1
    tile_click(editor, 0, 2)
    editor.draw()
    assert editor.preview.builds == 2
    key(editor, pygame.K_t)
    editor.draw()
    assert editor.preview.builds == 3
    key(editor, pygame.K_v)
    editor.draw()
    assert editor.preview.builds == 4


@pytest.mark.parametrize(
    ("path", "point", "message"),
    [
        ([], (1, 2), "left edge"),
        ([[0, 2]], (0, 2), "different tile"),
        ([[0, 2]], (3, 3), "same row"),
        ([[0, 2], [8, 2]], (5, 2), "retrace"),
        ([[0, 2], [8, 2], [8, 7], [4, 7]], (4, 0), "cross"),
    ],
)
def test_invalid_waypoint_rejected(game, path, point, message):
    editor = game.editor
    editor.path = path
    before = [p[:] for p in path]
    tile_click(editor, *point)
    assert editor.path == before
    assert message in editor.message


def test_other_route_intersection_rejected(game):
    editor = game.editor
    editor.routes = [[[0, 4], [10, 4], [10, 8], [25, 8]], [[0, 10], [15, 10]]]
    editor.active_route = 1
    tile_click(editor, 15, 4)
    assert editor.path == [[0, 10], [15, 10]]
    assert "share or cross" in editor.message
    assert waypoint_error(editor.routes, 1, (25, 10)) is None
    tile_click(editor, 25, 10)
    assert editor.route_ready()
    assert custom_maps.validate(editor.data())


def test_cannot_start_route_on_existing_spawn(game):
    editor = game.editor
    editor.path = [[0, 3], [25, 3]]
    editor.add_route()
    tile_click(editor, 0, 3)
    assert editor.path == []
    assert "share or cross" in editor.message


def test_route_buttons_and_cache_reuse(game):
    editor = game.editor
    editor.path = [[0, 3], [25, 3]]
    click(editor, (845, 22))
    tile_click(editor, 0, 12)
    tile_click(editor, 25, 12)
    editor.draw()
    before = editor.preview.builds
    click(editor, editor.route_buttons()[0][0].center)
    assert editor.active_route == 0
    editor.draw()
    assert editor.preview.builds == before
    click(editor, (960, 22))
    assert editor.routes == [[[0, 12], [25, 12]]]


def test_sidebar_buttons_fit_and_do_not_overlap(game):
    editor = game.editor
    editor.theme = themes.resolve("volcanic_wasteland")
    buttons = editor.buttons()
    for i, (rect, label, _) in enumerate(buttons):
        assert pygame.Rect(1040, 80, 240, 640).contains(rect)
        assert game.small_font.size(label)[0] <= rect.width - 6
        assert not any(rect.colliderect(other) for other, *_ in buttons[i + 1 :])


def test_theme_revision_keeps_original_and_waves(game):
    editor = game.editor
    editor.routes = [[[0, 3], [25, 3]], [[0, 12], [25, 12]]]
    editor.wave_editor.load([{"interval": 0.5, "groups": [{"enemy": "grunt", "count": 3}]}])
    original = editor.save()
    original_data = custom_maps.read_map(original)
    assert "theme" not in original_data
    editor.cycle_theme()
    revision = editor.save()
    assert revision != original
    assert custom_maps.read_map(original) == original_data
    assert custom_maps.read_map(revision) == {**original_data, "theme": "woodlands"}
    for _ in range(4):
        editor.cycle_theme()
    assert editor.save() == original


def test_shortcuts_do_not_leak_from_modals(game):
    editor = game.editor
    editor.begin_name()
    key(editor, pygame.K_t)
    key(editor, pygame.K_v)
    assert editor.theme == themes.DEFAULT and editor.artwork
    key(editor, pygame.K_RETURN)
    key(editor, pygame.K_w)
    key(editor, pygame.K_t)
    key(editor, pygame.K_v)
    assert editor.theme == themes.DEFAULT and editor.artwork
    assert editor.wave_editor.open


def test_draft_board_empty_spawn_and_exit_markers():
    board = DraftBoard(themes.DEFAULT, ((), ((0, 7), (4, 7))))
    assert board.spawn_tiles == {(0, 7)}
    assert board.exit_tiles == set()
    assert not board.is_buildable((2, 7))
    assert board.is_buildable((25, 7))
