"""Read-only draft geometry and cached map-editor artwork, including incomplete routes."""

import pygame

from simple_tower_defense import settings
from simple_tower_defense.core.game_map import GameMap
from simple_tower_defense.ui.environment import Environment
from simple_tower_defense.ui.sprites import draw_terrain


def segment(start, end):
    """Tiles after start through end, rejecting diagonal and zero-length segments."""
    x, y = start
    a, b = end
    if (x == a) == (y == b):
        raise ValueError("Choose a different tile in the same row or column.")
    dx, dy = (a > x) - (a < x), (b > y) - (b < y)
    return tuple((x + i * dx, y + i * dy) for i in range(1, abs(a - x) + abs(b - y) + 1))


def draft_tiles(path):
    """Expand a partial route without requiring an exit."""
    if not path:
        return set()
    tiles = {tuple(path[0])}
    for start, end in zip(path, path[1:], strict=False):
        tiles.update(segment(start, end))
    return tiles


def waypoint_error(paths, active, point):
    """Prevent intersections and retracing immediately, before mutating the draft."""
    route = paths[active]
    if not route:
        if point[0] != 0:
            return "First waypoint must be on the left edge."
        proposed = {tuple(point)}
    else:
        try:
            proposed = set(segment(route[-1], point))
        except ValueError as error:
            return str(error)
        if proposed & draft_tiles(route):
            return "Route cannot cross or retrace itself."
    for i, other in enumerate(paths):
        if i != active and proposed & draft_tiles(other):
            return "Different routes cannot share or cross tiles."
    return None


class DraftBoard:
    """Adapt draft routes to the normal gameplay renderer without saving a map."""

    columns = settings.GRID_COLUMNS
    rows = settings.GRID_ROWS
    tile_size = settings.TILE_SIZE
    draw = GameMap.draw
    grid_to_pixel = GameMap.grid_to_pixel
    is_buildable = GameMap.is_buildable

    def __init__(self, theme, paths):
        self.theme = theme
        self.routes = paths
        self.path = paths[0]
        self.path_tiles = set()
        self.spawn_tiles = set()
        self.exit_tiles = set()
        self.tile_routes = {}
        for path in paths:
            tiles = draft_tiles(path)
            self.path_tiles.update(tiles)
            self.tile_routes.update({tile: tiles for tile in tiles})
            if path:
                self.spawn_tiles.add(tuple(path[0]))
                if len(path) > 1 and path[-1][0] == self.columns - 1:
                    self.exit_tiles.add(tuple(path[-1]))


class EditorPreview:
    """Cache the base preview until the theme, geometry or view changes."""

    def __init__(self):
        self.key = None
        self.surface = None
        self.board = None
        self.environment = None
        self.builds = 0

    def draw(self, screen, theme, paths, artwork):
        key = (theme, tuple(tuple(map(tuple, path)) for path in paths), artwork)
        if self.key != key:
            board = DraftBoard(theme, key[1])
            full = pygame.Surface((settings.MAP_WIDTH, settings.SCREEN_HEIGHT))
            environment = None
            if artwork:
                draw_terrain(full, board)
                environment = Environment(board)
                environment.draw(full, ())
            else:
                board.draw(full)
            self.surface = full.subsurface(
                (0, settings.HUD_HEIGHT, settings.MAP_WIDTH, settings.MAP_HEIGHT)
            ).copy()
            self.key = key
            self.board = board
            self.environment = environment
            self.builds += 1
        screen.blit(self.surface, (0, settings.HUD_HEIGHT))
