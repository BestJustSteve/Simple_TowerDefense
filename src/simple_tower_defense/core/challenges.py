"""Optional, deterministic challenge rules and independent personal bests."""

from dataclasses import dataclass

from simple_tower_defense.core import difficulty, endless


@dataclass(frozen=True, slots=True)
class Modifier:
    name: str
    description: str


MODIFIERS = {
    "iron": Modifier("Iron Defense", "25% fewer starting lives"),
    "scarcity": Modifier("Resource Scarcity", "25% less earned gold"),
    "reinforced": Modifier("Reinforced Enemies", "25% more enemy health"),
    "relentless": Modifier("Relentless Assault", "20% shorter spawn intervals"),
    "arsenal": Modifier("Limited Arsenal", "Arrow, Cannon and Frost only"),
    "no_repair": Modifier("No Second Chances", "Emergency Repairs disabled"),
    "specialist": Modifier("Specialist Defense", "Tower level capped at 2"),
}
LIMITED_TOWERS = frozenset(("arrow", "cannon", "frost"))


def normalize(ids):
    """Return a canonical tuple; reject unknown, duplicate or malformed IDs."""
    if not isinstance(ids, (list, tuple)):
        raise ValueError("Invalid challenge modifiers.")
    if any(not isinstance(key, str) or key not in MODIFIERS for key in ids):
        raise ValueError("Unknown challenge modifier.")
    if len(ids) != len(set(ids)):
        raise ValueError("Duplicate challenge modifier.")
    return tuple(key for key in MODIFIERS if key in ids)


def validate(ids, filename, mode):
    ids = normalize(ids)
    if ids and (filename not in difficulty.LEVELS or mode not in ("Classic", "Endless")):
        raise ValueError("Challenges require a built-in Classic or Endless battlefield.")
    return ids


def resources(board, mode, ids):
    gold, lives = difficulty.resources(board, mode)
    return gold, max(1, lives * 3 // 4) if "iron" in ids else lives


def income(amount, ids):
    return amount * 3 // 4 if "scarcity" in ids else amount


def scale_enemies(enemies, ids):
    if "reinforced" not in ids:
        return enemies
    return {
        key: {**stats, "health": max(1, round(stats["health"] * 1.25))}
        for key, stats in enemies.items()
    }


def interval_scale(ids):
    return 0.8 if "relentless" in ids else 1.0


def tower_allowed(kind, ids):
    return "arsenal" not in ids or kind in LIMITED_TOWERS


def max_level(ids):
    return 2 if "specialist" in ids else 3


def record_key(filename, difficulty_mode, mode, ids):
    ids = validate(ids, filename, mode)
    if not ids:
        raise ValueError("Empty challenge record.")
    return endless.record_key(filename, difficulty_mode, mode) + "|" + ",".join(ids)


def best(records, filename, difficulty_mode, mode, ids):
    records = records or {}
    entries = records.get("challenges", {})
    if not isinstance(entries, dict) or not ids:
        return {}
    entry = entries.get(record_key(filename, difficulty_mode, mode, ids))
    return entry if isinstance(entry, dict) else {}
