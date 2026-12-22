"""Run deterministic, automated balance probes using the real combat and economy.

The strategy is deliberately simple, not an optimal player or a difficulty guarantee.
Every run uses an isolated temporary save directory and a fixed 1/20-second step.
"""

import argparse
import os
import tempfile
from contextlib import contextmanager
from dataclasses import dataclass

import pygame

from simple_tower_defense import settings
from simple_tower_defense.core import campaign, difficulty
from simple_tower_defense.game import Game

STEP = 0.05
MAX_STEPS_PER_WAVE = 24_000
MIXED = (
    "arrow",
    "arrow",
    "cannon",
    "arrow",
    "frost",
    "rapid",
    "cannon",
    "lightning",
    "sniper",
    "mortar",
)


@contextmanager
def isolated_game():
    """Never touch normal player saves, even when the caller already has an override."""
    variables = ("SDL_VIDEODRIVER", "SDL_AUDIODRIVER", "SIMPLE_TOWER_DEFENSE_SAVE_DIR")
    previous = {name: os.environ.get(name) for name in variables}
    with tempfile.TemporaryDirectory(prefix="tower-balance-") as directory:
        os.environ.update(
            SDL_VIDEODRIVER="dummy",
            SDL_AUDIODRIVER="dummy",
            SIMPLE_TOWER_DEFENSE_SAVE_DIR=directory,
        )
        try:
            game = Game()
            game.audio.muted = True
            yield game
        finally:
            pygame.quit()
            for name, value in previous.items():
                if value is None:
                    os.environ.pop(name, None)
                else:
                    os.environ[name] = value


@dataclass(frozen=True)
class Result:
    level: str
    difficulty: str
    mode: str
    strategy: str
    outcome: str
    waves: int
    lives: int
    initial_lives: int
    kills: int
    gold: int
    towers: int


class Builder:
    """Choose buildable positions by diminishing returns on road coverage."""

    def __init__(self, game, strategy):
        self.game = game
        self.order = ("arrow",) if strategy == "arrow" else MIXED
        self.tiles = tuple(sorted(game.game_map.path_tiles))
        self.ground = tuple(
            (x, y)
            for y in range(game.game_map.rows)
            for x in range(game.game_map.columns)
            if game.game_map.is_buildable((x, y))
        )
        self.coverage = [0] * len(self.tiles)
        self.cache = {}
        self.built = 0

    def coverage_for(self, tile, reach):
        key = tile, reach
        if key not in self.cache:
            x, y = tile
            size = self.game.game_map.tile_size
            self.cache[key] = tuple(
                i
                for i, (a, b) in enumerate(self.tiles)
                if ((a - x) * size) ** 2 + ((b - y) * size) ** 2 <= reach**2
            )
        return self.cache[key]

    def best_tile(self, config):
        available = (tile for tile in self.ground if tile not in self.game.placement.towers)

        def score(tile):
            return sum(1 / (1 + self.coverage[i]) for i in self.coverage_for(tile, config.range))

        tile = max(available, key=score, default=None)
        return tile if tile is not None and self.coverage_for(tile, config.range) else None

    def spend(self):
        game = self.game
        while len(game.placement.towers) < 24:
            kind = self.order[self.built % len(self.order)]
            if not game.tower_available(kind):
                kind = "arrow"
            config = game.tower_configs[kind]
            if config.cost > game.gold:
                kind = "arrow"
                config = game.tower_configs[kind]
                if config.cost > game.gold:
                    break
            tile = self.best_tile(config)
            if tile is None:
                break
            game.select_tower_type(kind)
            if not game.purchase_tower(tile):
                raise RuntimeError("Probe selected an invalid tower placement.")
            self.built += 1
            for i in self.coverage_for(tile, config.range):
                self.coverage[i] += 1
        if len(game.placement.towers) >= 24:
            for tower in game.placement.towers.values():
                game.selected_tower = tower
                while tower.upgrade_cost is not None and tower.upgrade_cost <= game.gold:
                    game.upgrade_selected()
                if tower.specialization_cost is not None and tower.specialization_cost <= game.gold:
                    game.specialize_selected("power")
        game.clear_selection()


def probe(game, level, mode, profile, strategy, limit):
    if mode == "Campaign" and level not in campaign.unlocked_stages(game.store.read("records")):
        raise ValueError("Campaign probes must run sequentially from stage one.")
    game.new_run(settings.MAPS_DIRECTORY / level, profile, mode)
    initial_lives = game.lives
    builder = Builder(game, strategy)
    completed = 0
    while not (game.victory or game.game_over) and completed < limit:
        builder.spend()
        game.start_wave()
        for _ in range(MAX_STEPS_PER_WAVE):
            game.update(STEP)
            if not game.wave_active:
                break
        else:
            raise RuntimeError(f"Probe exceeded wave time budget: {level}, wave {game.wave}")
        completed = game.run_statistics["counts"]["waves"]
    outcome = "victory" if game.victory else "defeat" if game.game_over else "wave limit"
    return Result(
        level,
        profile,
        mode,
        strategy,
        outcome,
        completed,
        game.lives,
        initial_lives,
        game.kills,
        game.gold,
        len(game.placement.towers),
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--mode", choices=("Classic", "Campaign", "Endless"), default="Classic")
    parser.add_argument("--difficulty", choices=difficulty.PROFILES, default="Normal")
    parser.add_argument("--strategy", choices=("mixed", "arrow"), default="mixed")
    parser.add_argument("--level", type=int, choices=range(1, 11))
    parser.add_argument("--waves", type=int, default=10)
    args = parser.parse_args()
    if not 1 <= args.waves <= 100:
        parser.error("--waves must be 1–100.")
    if args.mode == "Campaign" and (args.level or args.waves < 10):
        parser.error("Campaign requires the sequential ten-stage run.")
    levels = (f"level_{args.level:02}.json",) if args.level else tuple(difficulty.LEVELS)
    print(f"{args.mode} / {args.difficulty} / {args.strategy} | fixed {STEP}s updates")
    print("Stage   Outcome     Waves     Lives   Kills    Gold  Towers", flush=True)
    with isolated_game() as game:
        for level in levels:
            result = probe(game, level, args.mode, args.difficulty, args.strategy, args.waves)
            print(
                f"{level[6:8]:>5}   {result.outcome:<10} {result.waves:>5} "
                f"{result.lives:>4}/{result.initial_lives:<4} {result.kills:>6} "
                f"{result.gold:>7} {result.towers:>7}",
                flush=True,
            )
            if args.mode == "Campaign" and result.outcome != "victory":
                print("Campaign halted: the next stage remains locked.")
                break
    print("Automated strategy, not proof of optimal play or difficulty.")


if __name__ == "__main__":
    main()
