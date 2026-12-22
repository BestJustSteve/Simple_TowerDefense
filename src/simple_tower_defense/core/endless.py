"""Deterministic, bounded-cost survival wave generation."""

from simple_tower_defense.core.bosses import endless_bosses
from simple_tower_defense.core.wave_config import Wave

MODES = ("Classic", "Endless", "Campaign")
MAX_WAVE = 1_000_000_000


def generate_wave(number: int, interval_scale: float = 1.0) -> Wave:
    """Generate a wave without retaining all previous waves."""
    if not 1 <= number <= MAX_WAVE:
        raise ValueError("Invalid survival wave number.")
    groups = [("grunt", min(60, 5 + 2 * (number - 1)))]
    for kind, unlock, cap in (
        ("runner", 2, 35),
        ("guard", 3, 25),
        ("tank", 4, 20),
        ("healer", 6, 12),
    ):
        if number >= unlock:
            groups.append((kind, min(cap, number - unlock + 1)))
    # Replace part of the existing population rather than increasing the wave cap.
    substitutions = {"guard": ("bulwark", 11, 10), "runner": ("specter", 14, 12)}
    queue = []
    for kind, count in groups:
        if kind in substitutions:
            advanced, unlock, limit = substitutions[kind]
            replacements = min(count, limit, max(0, number - unlock + 1))
            # Keep the original group order and replace its last members.
            queue.extend([kind] * (count - replacements))
            queue.extend([advanced] * replacements)
        else:
            queue.extend([kind] * count)
    enemies = tuple(queue)
    enemies += endless_bosses(number)
    return Wave(max(0.35, 1.5 - 0.045 * (number - 1)) * interval_scale, enemies)


def scale_health(enemy_types: dict, number: int) -> dict:
    """Scale the difficulty-adjusted baseline, never the previous wave."""
    factor = 1 + 0.12 * (number - 1)
    return {
        kind: {**stats, "health": max(1, round(stats["health"] * factor))}
        for kind, stats in enemy_types.items()
    }


def record_key(filename: str, difficulty: str, mode: str = "Classic") -> str:
    key = filename if difficulty == "Normal" else f"{filename}:{difficulty}"
    return key if mode == "Classic" else f"{key}:{mode}"
