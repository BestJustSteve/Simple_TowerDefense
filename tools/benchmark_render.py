"""Measure crowded battlefield rendering with actual Pygame artwork on a dummy display."""

import argparse
import random
from time import perf_counter

from playtest_balance import isolated_game

from simple_tower_defense import settings
from simple_tower_defense.core.performance import summarize
from simple_tower_defense.entities import tower as tower_module
from simple_tower_defense.entities.enemy import Enemy
from simple_tower_defense.ui import sprites


def populate(game, enemy_count, tower_count):
    """Create a repeatable visual-only stress scene without changing player records."""
    game.reset_level(settings.MAPS_DIRECTORY / "level_10.json")
    rng = random.Random(86)
    board = game.game_map
    tiles = [
        (x, y)
        for y in range(board.rows)
        for x in range(board.columns)
        if board.is_buildable((x, y))
    ]
    configs = tuple(game.tower_configs.values())
    for i, tile in enumerate(rng.sample(tiles, min(tower_count, len(tiles)))):
        config = configs[i % len(configs)]
        tower = game.placement.place(tile, config, config.cost)
        tower.direction.rotate_ip(rng.uniform(0, 360))
    game.selected_tower = next(
        (tower for tower in game.placement.towers.values() if tower.config.id == "sniper"), None
    )
    routes = board.get_routes()
    types = tuple(game.enemy_types)
    for i in range(enemy_count):
        kind = types[i % len(types)]
        enemy = Enemy(routes[i % len(routes)], kind=kind, **game.enemy_types[kind])
        enemy.update(rng.uniform(0.05, enemy.remaining_distance / enemy.speed * 0.95))
        game.enemies.append(enemy)


def measure(game, frames):
    """Alternate uncached and cached rendering on the same fixed scene."""
    rotation = sprites.cardinal_rotation
    overlay = tower_module.range_overlay
    samples = [[], []]
    try:
        for _ in range(5):
            game.render()
        for trial in range(frames):
            game.environment.advance(1 / 60)
            order = (0, 1) if trial % 2 == 0 else (1, 0)
            for i in order:
                sprites.cardinal_rotation = rotation if i else rotation.__wrapped__
                tower_module.range_overlay = overlay if i else overlay.__wrapped__
                start = perf_counter()
                game.render()
                samples[i].append((perf_counter() - start) * 1000)
    finally:
        sprites.cardinal_rotation = rotation
        tower_module.range_overlay = overlay
    return [summarize(values) for values in samples]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--enemies", type=int, default=250)
    parser.add_argument("--towers", type=int, default=100)
    parser.add_argument("--frames", type=int, default=100)
    args = parser.parse_args()
    if not 1 <= args.enemies <= 2000 or not 1 <= args.towers <= 416 or not 1 <= args.frames <= 1000:
        parser.error("Use 1–2000 enemies, 1–416 towers and 1–1000 frames.")
    with isolated_game() as game:
        populate(game, args.enemies, args.towers)
        results = measure(game, args.frames)
        print(
            f"Ember Bastion: {len(game.enemies)} enemies, "
            f"{len(game.placement.towers)} towers, {args.frames} frames"
        )
        for label, (mean, p95) in zip(("Uncached", "Cached"), results, strict=True):
            print(f"{label}: mean render {mean:.3f} ms | P95 render {p95:.3f} ms")
        print("Dummy-display render only; no combat updates or hardware FPS guarantee.")


if __name__ == "__main__":
    main()
