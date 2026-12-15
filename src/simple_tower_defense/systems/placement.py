"""Tower placement validation and management."""

from simple_tower_defense.core.game_map import GameMap
from simple_tower_defense.core.tower_config import TowerConfig
from simple_tower_defense.entities.tower import Tower


class TowerPlacement:
    """Manages tower locations and placement rules."""

    def __init__(self, game_map: GameMap) -> None:
        self.game_map = game_map

        self.towers: dict[tuple[int, int], Tower] = {}

    def is_occupied(
        self,
        grid_position: tuple[int, int],
    ) -> bool:
        """Return whether a tower occupies a tile."""

        return grid_position in self.towers

    def can_place(
        self,
        grid_position: tuple[int, int],
        config: TowerConfig,
        available_gold: int,
    ) -> bool:
        """Validate location and purchasing requirements."""

        return (
            self.game_map.is_buildable(grid_position)
            and not self.is_occupied(grid_position)
            and available_gold >= config.cost
        )

    def place(
        self,
        grid_position: tuple[int, int],
        config: TowerConfig,
        available_gold: int,
    ) -> Tower | None:
        """Create a tower if placement is valid."""

        if not self.can_place(
            grid_position,
            config,
            available_gold,
        ):
            return None

        tower = Tower(
            grid_position=grid_position,
            position=self.game_map.grid_to_pixel(grid_position),
            config=config,
        )

        self.towers[grid_position] = tower

        return tower

    def get_tower(
        self,
        grid_position: tuple[int, int],
    ) -> Tower | None:
        """Retrieve the tower occupying a tile."""

        return self.towers.get(grid_position)
