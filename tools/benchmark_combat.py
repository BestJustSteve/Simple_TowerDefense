"""Repeatable synthetic targeting benchmark (no display or save files required)."""

import argparse
import random
from dataclasses import dataclass
from time import perf_counter

from simple_tower_defense.core.performance import summarize
from simple_tower_defense.core.spatial import EnemyIndex, should_index


@dataclass(frozen=True)
class Point:
    x: float
    y: float


@dataclass(frozen=True)
class Target:
    position: Point
    order: int


def workload(enemy_count, tower_count, layout):
    rng = random.Random(78)
    positions = []
    for _ in range(enemy_count):
        if layout == "clustered":
            positions.append(Point(rng.uniform(420, 580), rng.uniform(320, 480)))
        else:
            positions.append(Point(rng.uniform(20, 1020), rng.choice((180, 340, 500, 660))))
    enemies = [Target(position, i) for i, position in enumerate(positions)]
    queries = [
        (Point(rng.uniform(20, 1020), rng.uniform(100, 700)), rng.choice((115, 140, 230, 300)))
        for _ in range(tower_count)
    ]
    return enemies, queries


def target_for(enemies, center, radius):
    return max(
        (
            enemy
            for enemy in enemies
            if (enemy.position.x - center.x) ** 2 + (enemy.position.y - center.y) ** 2 <= radius**2
        ),
        key=lambda enemy: enemy.order,
        default=None,
    )


def execute(enemies, queries, indexed):
    index = EnemyIndex(enemies) if indexed and should_index(enemies, len(queries)) else None
    candidates = 0
    results = []
    for point, radius in queries:
        pool = enemies if index is None else index.nearby(point, radius)
        candidates += len(pool)
        results.append(target_for(pool, point, radius))
    return results, candidates


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--enemies", type=int, default=250)
    parser.add_argument("--towers", type=int, default=100)
    parser.add_argument("--iterations", type=int, default=100)
    parser.add_argument("--layout", choices=("lanes", "clustered"), default="lanes")
    args = parser.parse_args()
    if min(args.enemies, args.towers, args.iterations) < 1:
        parser.error("Counts and iterations must be positive.")
    enemies, queries = workload(args.enemies, args.towers, args.layout)
    baseline, scan_count = execute(enemies, queries, False)
    optimized, index_count = execute(enemies, queries, True)
    if baseline != optimized:
        raise RuntimeError("Target results differ.")
    samples = [[], []]
    # Alternate the measurement order to reduce systematic timing bias.
    for trial in range(args.iterations):
        order = (0, 1) if trial % 2 == 0 else (1, 0)
        for i in order:
            start = perf_counter()
            execute(enemies, queries, bool(i))
            samples[i].append((perf_counter() - start) * 1000)
    print(f"Layout: {args.layout} | enemies: {args.enemies} | towers: {args.towers}")
    print("Target results identical. Index construction included in timing.")
    print(f"{'Method':<18} {'Candidates':>12} {'Mean ms':>10} {'P95 ms':>10}")
    for name, count, values in zip(
        ("Full scan", "Adaptive index"), (scan_count, index_count), samples, strict=True
    ):
        mean, p95 = summarize(values)
        print(f"{name:<18} {count:>12} {mean:>10.3f} {p95:>10.3f}")
    print("Synthetic targeting only; not whole-game FPS or a CI speed threshold.")


if __name__ == "__main__":
    main()
