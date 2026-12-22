"""Validate and store immutable, shareable custom battlefields."""

import hashlib
import json
import os
import re
import tempfile
from pathlib import Path

from simple_tower_defense.core import custom_waves, routes, themes

COLUMNS, ROWS, TILE = 26, 16, 40
FILENAME = re.compile(r"custom_[0-9a-f]{64}\.json")


def integer(value, low, high):
    return type(value) is int and low <= value <= high


def validate(data):
    """Return canonical map data; reject malformed or intersecting routes."""
    if not isinstance(data, dict):
        raise ValueError("Expected a JSON object.")
    name = data.get("name")
    if not isinstance(name, str) or not 1 <= len(name.strip()) <= 32:
        raise ValueError("Map name must contain 1-32 characters.")
    if not name.isprintable():
        raise ValueError("Map name must be printable.")
    if any(
        type(data.get(k)) is not int or data[k] != v
        for k, v in (("columns", COLUMNS), ("rows", ROWS), ("tile_size", TILE))
    ):
        raise ValueError("Map must be 26 x 16 with 40-pixel tiles.")
    gold, lives = data.get("starting_gold"), data.get("starting_lives")
    if not integer(gold, 50, 10000) or not integer(lives, 2, 100):
        raise ValueError("Gold: 50-10000; lives: 2-100.")
    path = data.get("path")
    if not isinstance(path, list) or not 2 <= len(path) <= COLUMNS * ROWS:
        raise ValueError("Add at least two waypoints.")
    for point in path:
        if (
            not isinstance(point, list)
            or len(point) != 2
            or not (integer(point[0], 0, COLUMNS - 1) and integer(point[1], 0, ROWS - 1))
        ):
            raise ValueError("Waypoint outside battlefield.")
    if path[0][0] != 0 or path[-1][0] != COLUMNS - 1:
        raise ValueError("Spawn on left edge; exit on right edge.")
    visited = {tuple(path[0])}
    for (x, y), (a, b) in zip(path, path[1:], strict=False):
        if (x == a) == (y == b):
            raise ValueError("Segments must be straight and nonzero.")
        dx = (a > x) - (a < x)
        dy = (b > y) - (b < y)
        while (x, y) != (a, b):
            x, y = x + dx, y + dy
            if (x, y) in visited:
                raise ValueError("Path cannot cross or retrace itself.")
            visited.add((x, y))
    result = {
        "name": name.strip(),
        "columns": COLUMNS,
        "rows": ROWS,
        "tile_size": TILE,
        "starting_gold": gold,
        "starting_lives": lives,
        "path": path,
    }
    theme = themes.for_map(data)
    if theme.id != themes.DEFAULT_ID:
        result["theme"] = theme.id
    additional = routes.validate_additional(path, data.get("additional_paths", []), COLUMNS, ROWS)
    if additional:
        result["additional_paths"] = additional
    if "waves" in data:
        result["waves"] = custom_waves.validate(data["waves"])
    return result


def filename(data):
    canonical = json.dumps(validate(data), sort_keys=True, ensure_ascii=True)
    return "custom_" + hashlib.sha256(canonical.encode()).hexdigest() + ".json"


def read_map(path):
    path = Path(path)
    with path.open(encoding="utf-8-sig") as file:
        raw = file.read(65537)
    if len(raw) > 65536:
        raise ValueError("Map file too large.")
    return validate(json.loads(raw))


def save_map(directory, data):
    data = validate(data)
    name = filename(data)
    directory = Path(directory)
    directory.mkdir(parents=True, exist_ok=True)
    destination = directory / name
    temporary = None
    try:
        with tempfile.NamedTemporaryFile(
            mode="w", encoding="utf-8", dir=directory, delete=False
        ) as file:
            temporary = Path(file.name)
            json.dump({**data, "id": destination.stem}, file, indent=2)
            file.flush()
            os.fsync(file.fileno())
        os.replace(temporary, destination)
    finally:
        if temporary is not None:
            temporary.unlink(missing_ok=True)
    return destination


def resolve(directory, name):
    if not isinstance(name, str) or not FILENAME.fullmatch(name):
        raise ValueError("Invalid custom map identifier.")
    path = Path(directory) / name
    if filename(read_map(path)) != name:
        raise ValueError("Custom map changed; import it as a new map.")
    return path


def library(directory):
    result = []
    for path in sorted(Path(directory).glob("custom_*.json")):
        try:
            resolve(directory, path.name)
            result.append(path)
        except (OSError, ValueError):
            continue
    return result
