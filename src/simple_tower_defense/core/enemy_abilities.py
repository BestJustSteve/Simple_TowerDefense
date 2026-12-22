"""Deterministic late-wave enemy abilities and isolated per-enemy state."""

from dataclasses import dataclass
from math import ceil


@dataclass(frozen=True)
class AbilityProfile:
    shield_fraction: float = 0.0
    slow_resistance: float = 0.0
    regen_fraction: float = 0.0
    regen_delay: float = 0.0
    enrage_threshold: float = 0.0
    enrage_speed: float = 1.0
    heavy_hit_threshold: int = 0
    heavy_hit_resistance: float = 0.0
    evade_every: int = 0


NEUTRAL = AbilityProfile()
UNLOCKS = {
    "guard": (5, AbilityProfile(shield_fraction=0.20)),
    "tank": (6, AbilityProfile(slow_resistance=0.50)),
    "healer": (7, AbilityProfile(regen_fraction=0.02, regen_delay=2.0)),
    "boss": (10, AbilityProfile(enrage_threshold=0.40, enrage_speed=1.25)),
    "bulwark": (1, AbilityProfile(heavy_hit_threshold=35, heavy_hit_resistance=0.50)),
    "specter": (1, AbilityProfile(evade_every=3)),
    "tempest": (1, AbilityProfile(slow_resistance=0.25)),
}


def profile_for(kind, wave_number):
    """Choose an ability without changing the wave composition."""
    unlock = UNLOCKS.get(kind)
    return unlock[1] if unlock and wave_number >= unlock[0] else NEUTRAL


def configure_wave(enemy_types, wave_number):
    """Copy scaled stats and attach late-wave abilities; never mutate baseline stats."""
    result = {}
    for kind, stats in enemy_types.items():
        entry = dict(stats)
        profile = profile_for(kind, wave_number)
        if profile != NEUTRAL:
            entry["ability"] = profile
        result[kind] = entry
    return result


class AbilityState:
    """Mutable defensive state belonging to exactly one spawned enemy."""

    def __init__(self, profile, max_health):
        self.profile = profile if profile is not None else NEUTRAL
        self.max_shield = ceil(max_health * self.profile.shield_fraction)
        self.shield = self.max_shield
        self.regen_wait = 0.0
        self.hit_cycle = 0

    def absorb(self, damage):
        """Resolve post-armor evasion, heavy-hit resistance and shields before HP damage."""
        if damage <= 0:
            return 0
        if self.profile.evade_every:
            self.hit_cycle = (self.hit_cycle + 1) % self.profile.evade_every
            if self.hit_cycle == 0:
                return 0
        threshold = self.profile.heavy_hit_threshold
        if threshold and damage > threshold:
            damage = threshold + ceil(
                (damage - threshold) * (1 - self.profile.heavy_hit_resistance)
            )
        if self.profile.regen_fraction:
            self.regen_wait = self.profile.regen_delay
        absorbed = min(self.shield, damage)
        self.shield -= absorbed
        return damage - absorbed

    def adjust_slow(self, factor):
        """Reduce the strength (not duration) of an incoming slow."""
        return factor + (1 - factor) * self.profile.slow_resistance

    def regenerate(self, health, max_health, delta_time):
        """Heal only living enemies, respecting the damage-free delay."""
        if health <= 0 or not self.profile.regen_fraction:
            return health
        dt = max(0.0, delta_time)
        active = max(0.0, dt - self.regen_wait)
        self.regen_wait = max(0.0, self.regen_wait - dt)
        return min(max_health, health + max_health * self.profile.regen_fraction * active)

    def is_enraged(self, health, max_health):
        return (
            self.profile.enrage_speed > 1
            and 0 < health <= max_health * self.profile.enrage_threshold
        )

    def speed_multiplier(self, health, max_health):
        return self.profile.enrage_speed if self.is_enraged(health, max_health) else 1.0
