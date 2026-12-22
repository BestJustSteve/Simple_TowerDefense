"""Tile-based game map management."""

import json
from pathlib import Path

import pygame

from simple_tower_defense import settings
from simple_tower_defense.core import routes, themes


class GameMap:
    """Loads and manages a tile-based battlefield."""

    def __init__(self, file_path: Path) -> None:
        with file_path.open("r", encoding="utf-8") as file:
            data = json.load(file)

        self.name: str = data["name"]
        self.theme = themes.for_map(data)
        self.columns: int = data["columns"]
        self.rows: int = data["rows"]
        self.tile_size: int = data["tile_size"]

        self.starting_gold: int = data["starting_gold"]
        self.starting_lives: int = data["starting_lives"]

        self.path = [tuple(point) for point in data["path"]]

        self.validate()

        self.path_tiles = self.build_path_tiles()
        routes.attach_routes(self, file_path)

    def validate(self) -> None:
        """Validate map dimensions and path coordinates."""

        if min(self.columns, self.rows, self.tile_size) <= 0:
            raise ValueError("Map dimensions must be positive.")

        if self.columns * self.tile_size != settings.MAP_WIDTH:
            raise ValueError("Map width does not match the display.")

        if self.rows * self.tile_size != settings.MAP_HEIGHT:
            raise ValueError("Map height does not match the display.")

        if len(self.path) < 2:
            raise ValueError("A path requires at least two waypoints.")

        for x, y in self.path:
            if not (0 <= x < self.columns and 0 <= y < self.rows):
                raise ValueError(f"Waypoint outside map: {(x, y)}")

        for start, end in zip(self.path[:-1], self.path[1:], strict=True):
            if start[0] != end[0] and start[1] != end[1]:
                raise ValueError("Diagonal paths are not supported.")

    def build_path_tiles(self) -> set[tuple[int, int]]:
        """Expand waypoints into individual path tiles."""

        tiles: set[tuple[int, int]] = set()

        for start, end in zip(self.path[:-1], self.path[1:], strict=True):
            start_x, start_y = start
            end_x, end_y = end

            for x in range(
                min(start_x, end_x),
                max(start_x, end_x) + 1,
            ):
                for y in range(
                    min(start_y, end_y),
                    max(start_y, end_y) + 1,
                ):
                    tiles.add((x, y))

        return tiles

    def grid_to_pixel(
        self,
        position: tuple[int, int],
    ) -> tuple[float, float]:
        """Convert a grid coordinate to its pixel center."""

        x, y = position

        return (
            x * self.tile_size + self.tile_size / 2,
            settings.HUD_HEIGHT + y * self.tile_size + self.tile_size / 2,
        )

    def pixel_to_grid(
        self,
        position: tuple[int, int],
    ) -> tuple[int, int]:
        """Convert screen coordinates into grid coordinates."""

        x, y = position

        return (
            x // self.tile_size,
            (y - settings.HUD_HEIGHT) // self.tile_size,
        )

    def get_waypoints(self) -> list[tuple[float, float]]:
        """Return path waypoints in screen coordinates."""

        return [self.grid_to_pixel(point) for point in self.path]

    def get_routes(self):
        return routes.pixel_routes(self)

    def is_buildable(self, position: tuple[int, int]) -> bool:
        """Determine whether a tile permits construction."""

        x, y = position

        return 0 <= x < self.columns and 0 <= y < self.rows and position not in self.path_tiles

    def draw(self, screen: pygame.Surface) -> None:
        """Render the map and enemy path."""

        for row in range(self.rows):
            for column in range(self.columns):
                position = (column, row)

                rect = pygame.Rect(
                    column * self.tile_size,
                    settings.HUD_HEIGHT + row * self.tile_size,
                    self.tile_size,
                    self.tile_size,
                )

                color = self.theme.ground

                if position in self.path_tiles:
                    color = self.theme.road

                if position in self.spawn_tiles:
                    color = settings.SPAWN_COLOR

                elif position in self.exit_tiles:
                    color = settings.EXIT_COLOR

                pygame.draw.rect(screen, color, rect)

                pygame.draw.rect(
                    screen,
                    self.theme.grid,
                    rect,
                    1,
                )
