"""Deterministic, life-cycle-local boss phases and encounter selection."""

from dataclasses import dataclass
from math import ceil


@dataclass(frozen=True)
class BossProfile:
    names: tuple[str, str, str]
    speeds: tuple[float, float, float]
    shield_fraction: float = 0.0


PROFILES = {
    "aegis": BossProfile(("Guarded", "Fortified", "Last Stand"), (1.0, 1.0, 1.0), 0.12),
    "tempest": BossProfile(("Steady", "Surge", "Overdrive"), (1.0, 1.25, 1.5)),
}
BOSS_KINDS = ("boss", *PROFILES)
THRESHOLDS = (0.65, 0.30)


class BossState:
    """Track irreversible thresholds; healing cannot trigger them again."""

    def __init__(self, kind):
        self.profile = PROFILES[kind]
        self.phase = 0

    @property
    def name(self):
        return self.profile.names[self.phase]

    @property
    def speed_multiplier(self):
        return self.profile.speeds[self.phase]

    def after_damage(self, health, max_health):
        """Grant shields after a surviving hit crosses each new threshold."""
        if health <= 0:
            return 0
        updated = sum(health <= max_health * threshold for threshold in THRESHOLDS)
        transitions = max(0, updated - self.phase)
        self.phase = max(self.phase, updated)
        return transitions * ceil(max_health * self.profile.shield_fraction)


def endless_bosses(wave):
    """Keep the legacy five-wave cadence and boss count."""
    if wave % 5:
        return ()
    count = min(5, wave // 5)
    if wave < 15:
        return ("boss",) * count
    if wave < 30:
        kind = "aegis" if (wave // 5) % 2 else "tempest"
        return ("boss",) * (count - 1) + (kind,)
    return ("boss",) * (count - 2) + ("aegis", "tempest")


def active_bosses(enemies):
    """Closest to exit first, stable spawn order on ties."""
    return sorted(
        (e for e in enemies if e.kind in BOSS_KINDS and e.is_alive and not e.reached_exit),
        key=lambda enemy: enemy.remaining_distance,
    )


def phase_label(enemy):
    if enemy.boss_state is not None:
        return f"P{enemy.boss_state.phase + 1} {enemy.boss_state.name}"
    return "Enraged" if enemy.abilities.is_enraged(enemy.health, enemy.max_health) else "Normal"
