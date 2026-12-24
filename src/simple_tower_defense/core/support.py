"""Run-local command points, support power definitions and checkpoint validation."""

from dataclasses import dataclass
from math import isfinite

START_POINTS = 4
MAX_POINTS = 6
WAVE_POINTS = 2
METEOR_RADIUS = 90
METEOR_DAMAGE = 120
FREEZE_FACTOR = 0.15
FREEZE_DURATION = 2.5
REPAIR_LIVES = 2
REINFORCEMENT_GOLD = 60
OVERCHARGE_RATE = 1.5
WARP_RATE = 0.65


@dataclass(frozen=True)
class Power:
    name: str
    key: str
    cost: int
    cooldown: float
    description: str
    duration: float = 0


POWERS = {
    "meteor": Power("Meteor Strike", "Q", 3, 24, "120 damage within 90px"),
    "freeze": Power("Global Freeze", "W", 2, 18, "85% slow for 2.5s"),
    "repair": Power("Emergency Repairs", "E", 3, 30, "Restore up to 2 lives"),
    "overcharge": Power("Overcharge", "R", 2, 25, "50% faster fire for 6s", 6),
    "reinforce": Power("Reinforcements", "A", 2, 30, "Receive 60 gold"),
    "warp": Power("Time Warp", "D", 2, 25, "35% slower movement for 6s", 6),
}


class SupportState:
    def __init__(self):
        self.points = START_POINTS
        self.cooldowns = dict.fromkeys(POWERS, 0.0)
        self.remaining = {key: 0.0 for key, power in POWERS.items() if power.duration}
        self.panel_open = False
        self.aiming = False
        self.message = ""

    def affordable(self, key):
        return self.points >= POWERS[key].cost and self.cooldowns[key] <= 0

    def commit(self, key):
        if not self.affordable(key):
            return False
        power = POWERS[key]
        self.points -= power.cost
        self.cooldowns[key] = power.cooldown
        if power.duration:
            self.remaining[key] = power.duration
        return True

    def active_time(self, key, dt):
        return min(max(0.0, dt), self.remaining[key])

    def advance(self, dt, active):
        if not active:
            return
        dt = max(0.0, dt)
        for timers in (self.cooldowns, self.remaining):
            for key in timers:
                timers[key] = max(0.0, timers[key] - dt)

    def finish_wave(self, recharge):
        self.aiming = False
        for key in self.remaining:
            self.remaining[key] = 0.0
        if recharge:
            self.points = min(MAX_POINTS, self.points + WAVE_POINTS)

    def capture(self):
        return {"points": self.points, "cooldowns": self.cooldowns.copy()}

    @classmethod
    def restore(cls, raw):
        if not isinstance(raw, dict) or set(raw) != {"points", "cooldowns"}:
            raise ValueError("Invalid support state.")
        points, cooldowns = raw["points"], raw["cooldowns"]
        if type(points) is not int or not 0 <= points <= MAX_POINTS:
            raise ValueError("Invalid command points.")
        if not isinstance(cooldowns, dict) or set(cooldowns) != set(POWERS):
            raise ValueError("Invalid support cooldowns.")
        for key, value in cooldowns.items():
            if (
                type(value) not in (int, float)
                or not 0 <= value <= POWERS[key].cooldown
                or not isfinite(value)
            ):
                raise ValueError("Invalid support cooldown.")
        state = cls()
        state.points = points
        state.cooldowns = {key: float(value) for key, value in cooldowns.items()}
        return state
