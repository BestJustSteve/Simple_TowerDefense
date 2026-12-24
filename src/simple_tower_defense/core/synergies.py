"""Bounded, directional tower links; no persistent state or recursive buffs."""

from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class Synergy:
    partner: str
    percent: int
    requires_slowed: bool = False

    @property
    def label(self):
        condition = " slowed" if self.requires_slowed else ""
        return f"{self.partner.title()} +{self.percent}%{condition}"

    def damage(self, base, enemy):
        if self.requires_slowed and not (enemy.slow_remaining > 0 and enemy.slow_factor < 1):
            return base
        return base * (100 + self.percent) // 100


# Entries are ordered strongest first; a receiving tower gets at most one.
PROFILES = {
    "cannon": (Synergy("frost", 15, True),),
    "sniper": (Synergy("frost", 20, True),),
    "lightning": (Synergy("frost", 10, True),),
    "rapid": (Synergy("lightning", 15), Synergy("arrow", 10)),
    "mortar": (Synergy("cannon", 15),),
}
RADIUS_TILES = 2
OFFSETS = tuple(
    (dx, dy)
    for dx in range(-RADIUS_TILES, RADIUS_TILES + 1)
    for dy in range(-RADIUS_TILES, RADIUS_TILES + 1)
    if 0 < dx * dx + dy * dy <= RADIUS_TILES**2
)
LINK_COLOR = (113, 232, 198)


def find(receiver, towers):
    """Find the strongest available link in two tiles, including diagonals."""
    profiles = PROFILES.get(receiver.config.id)
    if not profiles:
        return None
    x, y = receiver.grid_position
    neighbors = {
        tower.config.id for dx, dy in OFFSETS if (tower := towers.get((x + dx, y + dy))) is not None
    }
    return next((profile for profile in profiles if profile.partner in neighbors), None)
