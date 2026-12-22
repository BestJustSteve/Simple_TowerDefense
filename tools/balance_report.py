"""Read-only tower and Endless scaling audit using actual project configuration."""

import argparse
import json
import math
from pathlib import Path

from simple_tower_defense.core import endless, enemy_abilities, specializations
from simple_tower_defense.core.tower_config import load_tower_configs

ROOT = Path(__file__).resolve().parents[1]


def tower_rows(configs):
    for config in configs.values():
        # Same rounding, level multipliers and economy as Tower.
        for label, level, profile in [
            ("L1", 1, specializations.NEUTRAL),
            ("L3", 3, specializations.NEUTRAL),
            *[
                (spec.name, 3, spec)
                for spec in specializations.SPECIALIZATIONS.get(config.id, {}).values()
            ],
        ]:
            cost = config.cost
            if level == 3:
                cost += math.ceil(config.cost * 0.75) + config.cost
            if profile != specializations.NEUTRAL:
                cost += math.ceil(config.cost * 0.75)
            damage = math.floor(config.damage * (1, 1.5, 2)[level - 1] * profile.damage + 0.5)
            cooldown = config.cooldown * (1, 0.9, 0.8)[level - 1] * profile.cooldown
            reach = config.range * (1, 1.1, 1.2)[level - 1] * profile.range
            dps = damage / cooldown
            yield config.id, label, cost, damage, reach, cooldown, dps, dps / cost * 100


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--waves", nargs="+", type=int, default=[1, 10, 25, 50, 100])
    args = parser.parse_args()
    if any(not 1 <= wave <= endless.MAX_WAVE for wave in args.waves):
        parser.error("Invalid Endless wave number.")
    configs = load_tower_configs(ROOT / "data" / "towers.json")
    print("Nominal single-target tower throughput before armor, misses and effects.")
    print(
        f"{'Tower':<10} {'Build':<12} {'Gold':>5} {'Damage':>7} {'Range':>7} "
        f"{'CD(s)':>7} {'DPS':>8} {'DPS/100g':>10}"
    )
    for tower, label, cost, damage, reach, cooldown, dps, efficiency in tower_rows(configs):
        print(
            f"{tower:<10} {label:<12} {cost:>5} {damage:>7} {reach:>7.1f} "
            f"{cooldown:>7.2f} {dps:>8.2f} {efficiency:>10.2f}"
        )
    types = json.loads((ROOT / "data" / "enemies.json").read_text(encoding="utf-8"))
    print("\nNormal Endless wave pressure (raw health + initial shields, before armor/healing).")
    print(f"{'Wave':>6} {'Count':>6} {'Interval':>9} {'Raw HP':>12} {'Shield HP':>12}")
    for number in args.waves:
        wave = endless.generate_wave(number)
        scaled = endless.scale_health(types, number)
        health = sum(scaled[kind]["health"] for kind in wave.enemies)
        shield = sum(
            math.ceil(
                scaled[kind]["health"] * enemy_abilities.profile_for(kind, number).shield_fraction
            )
            for kind in wave.enemies
        )
        print(f"{number:>6} {len(wave.enemies):>6} {wave.interval:>9.2f} {health:>12} {shield:>12}")
    print("\nRead-only audit. Splash, chain, slow, regeneration, range coverage and economy")
    print("affect practical performance; these figures do not prove that a tower is balanced.")


if __name__ == "__main__":
    main()
