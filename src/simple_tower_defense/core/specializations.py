"""Definitions for the two optional level-three tower specializations."""

from dataclasses import dataclass

BRANCHES = ("power", "utility")


@dataclass(frozen=True)
class Specialization:
    name: str
    damage: float = 1.0
    range: float = 1.0
    cooldown: float = 1.0


NEUTRAL = Specialization("Standard")
SPECIALIZATIONS = {
    "arrow": {
        "power": Specialization("Marksman", damage=1.35, range=1.10),
        "utility": Specialization("Volley", damage=1.05, cooldown=0.80),
    },
    "cannon": {
        "power": Specialization("Siege", damage=1.40),
        "utility": Specialization("Barrage", damage=1.05, cooldown=0.80),
    },
    "frost": {
        "power": Specialization("Shatter", damage=1.35),
        "utility": Specialization("Reach", range=1.25, cooldown=0.90),
    },
    "lightning": {
        "power": Specialization("Surge", damage=1.30),
        "utility": Specialization("Conduit", range=1.15, cooldown=0.85),
    },
    "sniper": {
        "power": Specialization("Deadeye", damage=1.30),
        "utility": Specialization("Watch", range=1.25, cooldown=0.90),
    },
    "rapid": {
        "power": Specialization("Heavy", damage=1.30),
        "utility": Specialization("Overdrive", cooldown=0.78),
    },
    "mortar": {
        "power": Specialization("Bombard", damage=1.35),
        "utility": Specialization("Battery", range=1.15, cooldown=0.85),
    },
}


def lookup(tower_id, branch):
    """Return a profile for a known tower and branch, or None for invalid input."""
    if not isinstance(branch, str):
        return None
    return SPECIALIZATIONS.get(tower_id, {}).get(branch)
