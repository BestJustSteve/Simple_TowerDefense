"""Load enemy archetypes and finite wave definitions."""

import json
import math
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True, slots=True)
class Wave:
    interval: float
    enemies: tuple[str, ...]


def load_waves(path: Path, enemy_types: dict) -> list[Wave]:
    waves = []
    for raw in json.loads(path.read_text(encoding="utf-8")):
        interval = raw["interval"]
        if not math.isfinite(interval) or interval <= 0:
            raise ValueError("Invalid wave interval.")
        queue = []
        for group in raw["groups"]:
            kind, count = group["enemy"], group["count"]
            if kind not in enemy_types or type(count) is not int or count <= 0:
                raise ValueError("Invalid wave group.")
            queue.extend([kind] * count)
        if not queue:
            raise ValueError("Empty wave.")
        waves.append(Wave(interval, tuple(queue)))
    if not waves:
        raise ValueError("No waves configured.")
    return waves
