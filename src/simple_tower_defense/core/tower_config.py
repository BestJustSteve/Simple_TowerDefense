"""Tower configuration loading and validation."""

import json
import math
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True, slots=True)
class TowerConfig:
    """Immutable configuration for a tower type."""

    id: str
    name: str
    description: str
    cost: int
    damage: int
    range: float
    cooldown: float
    projectile_speed: float
    color: tuple[int, int, int]

    def __post_init__(self) -> None:
        """Validate tower configuration values."""

        if not self.id or not self.name:
            raise ValueError("Tower ID and name are required.")

        if self.cost <= 0:
            raise ValueError("Tower cost must be positive.")

        if self.damage <= 0:
            raise ValueError("Tower damage must be positive.")

        attributes = (
            self.range,
            self.cooldown,
            self.projectile_speed,
        )

        if any(not math.isfinite(value) or value <= 0 for value in attributes):
            raise ValueError(
                "Tower range, cooldown, and projectile speed must be positive and finite."
            )

        if len(self.color) != 3 or any(
            not isinstance(channel, int) or not 0 <= channel <= 255 for channel in self.color
        ):
            raise ValueError("Tower color must be a valid RGB value.")


def load_tower_configs(
    file_path: Path,
) -> dict[str, TowerConfig]:
    """Load tower configurations from a JSON file."""

    with file_path.open("r", encoding="utf-8") as file:
        data = json.load(file)

    configurations: dict[str, TowerConfig] = {}

    for tower_id, values in data.items():
        configurations[tower_id] = TowerConfig(
            id=tower_id,
            name=values["name"],
            description=values["description"],
            cost=values["cost"],
            damage=values["damage"],
            range=values["range"],
            cooldown=values["cooldown"],
            projectile_speed=values["projectile_speed"],
            color=tuple(values["color"]),
        )

    if not configurations:
        raise ValueError("No tower configurations were found.")

    return configurations
