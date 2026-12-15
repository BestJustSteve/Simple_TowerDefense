"""Immutable tower configuration."""

import json
import math
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True, slots=True)
class TowerConfig:
    id: str
    name: str
    description: str
    cost: int
    damage: int
    range: float
    cooldown: float
    projectile_speed: float
    color: tuple[int, int, int]
    splash_radius: float = 0
    slow_factor: float = 1
    slow_duration: float = 0
    chain_targets: int = 1
    chain_range: float = 0

    def __post_init__(self) -> None:
        if not self.id or not self.name or self.cost <= 0 or self.damage <= 0:
            raise ValueError("Invalid tower identity, cost or damage.")
        if any(
            not math.isfinite(v) or v <= 0
            for v in (self.range, self.cooldown, self.projectile_speed)
        ):
            raise ValueError("Tower attributes must be positive and finite.")
        if len(self.color) != 3 or any(
            not isinstance(c, int) or not 0 <= c <= 255 for c in self.color
        ):
            raise ValueError("Invalid RGB color.")
        if not 0 < self.slow_factor <= 1 or self.chain_targets < 1:
            raise ValueError("Invalid special effect.")
        if any(
            not math.isfinite(v) or v < 0
            for v in (self.splash_radius, self.slow_duration, self.chain_range)
        ):
            raise ValueError("Invalid effect duration or range.")


def load_tower_configs(file_path: Path) -> dict[str, TowerConfig]:
    data = json.loads(file_path.read_text(encoding="utf-8"))
    configs = {}
    for key, values in data.items():
        configs[key] = TowerConfig(id=key, **(values | {"color": tuple(values["color"])}))
    if not configs:
        raise ValueError("No tower configurations found.")
    return configs
