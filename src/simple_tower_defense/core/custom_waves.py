"""Bounded, canonical custom wave definitions shared by editor and gameplay."""

import hashlib
import json
import math
from pathlib import Path

from simple_tower_defense.core.wave_config import Wave, load_waves

ENEMY_TYPES = (
    "grunt",
    "runner",
    "tank",
    "healer",
    "boss",
    "guard",
    "bulwark",
    "specter",
    "aegis",
    "tempest",
)
MAX_WAVES = 30
MAX_GROUPS = 12
MAX_ENEMIES = 250
MIN_INTERVAL = 0.1
MAX_INTERVAL = 10.0
MAX_BYTES = 65536


def validate(raw):
    """Return independent canonical wave data; reject malformed or excessive input."""
    if not isinstance(raw, list) or not 1 <= len(raw) <= MAX_WAVES:
        raise ValueError(f"Use 1-{MAX_WAVES} waves.")
    result = []
    for wave in raw:
        if not isinstance(wave, dict):
            raise ValueError("Each wave must be an object.")
        interval = wave.get("interval")
        if (
            type(interval) not in (int, float)
            or not MIN_INTERVAL <= interval <= MAX_INTERVAL
            or not math.isfinite(interval)
        ):
            raise ValueError("Spawn interval must be 0.1-10 seconds.")
        groups = wave.get("groups")
        if not isinstance(groups, list) or not 1 <= len(groups) <= MAX_GROUPS:
            raise ValueError(f"Use 1-{MAX_GROUPS} groups per wave.")
        clean = []
        total = 0
        for group in groups:
            if not isinstance(group, dict):
                raise ValueError("Each group must be an object.")
            kind, count = group.get("enemy"), group.get("count")
            if kind not in ENEMY_TYPES or type(count) is not int or not 1 <= count <= MAX_ENEMIES:
                raise ValueError("Invalid enemy type or quantity.")
            total += count
            if total > MAX_ENEMIES:
                raise ValueError(f"Maximum {MAX_ENEMIES} enemies per wave.")
            clean.append({"enemy": kind, "count": count})
        result.append({"interval": float(interval), "groups": clean})
    return result


def read(path):
    with Path(path).open(encoding="utf-8-sig") as file:
        raw = file.read(MAX_BYTES + 1)
    if len(raw) > MAX_BYTES:
        raise ValueError("Wave file too large.")
    return validate(json.loads(raw))


def export(directory, waves):
    """Write a content-derived standalone wave file without changing existing files."""
    raw = json.dumps(validate(waves), indent=2, sort_keys=True) + "\n"
    directory = Path(directory)
    directory.mkdir(parents=True, exist_ok=True)
    digest = hashlib.sha256(raw.encode("utf-8")).hexdigest()
    path = directory / f"waves_{digest}.json"
    if not path.exists():
        with path.open("x", encoding="utf-8") as file:
            file.write(raw)
    elif read(path) != validate(waves):
        raise ValueError("Existing export differs; move it before exporting.")
    return path


def compile_waves(raw, enemy_types):
    """Translate validated groups to the existing Wave objects in group order."""
    result = []
    for wave in validate(raw):
        queue = []
        for group in wave["groups"]:
            if group["enemy"] not in enemy_types:
                raise ValueError("Enemy configuration missing for custom wave.")
            queue.extend([group["enemy"]] * group["count"])
        result.append(Wave(wave["interval"], tuple(queue)))
    return result


def for_map(map_path, fallback_path, enemy_types, game_mode):
    """Use embedded waves only for Classic custom maps; preserve all other modes."""
    if game_mode == "Classic" and Path(map_path).name.startswith("custom_"):
        from simple_tower_defense.core import custom_maps

        data = custom_maps.read_map(map_path)
        if "waves" in data:
            return compile_waves(data["waves"], enemy_types)
    return load_waves(fallback_path, enemy_types)


def new_wave():
    return {"interval": 0.75, "groups": [{"enemy": "grunt", "count": 5}]}


def count_enemies(wave):
    return sum(group["count"] for group in wave["groups"])
