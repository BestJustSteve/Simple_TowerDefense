"""Broad-phase spatial query and bounded telemetry regressions."""

from dataclasses import dataclass
from random import Random

import pytest

from simple_tower_defense.core.performance import FrameMetrics, summarize
from simple_tower_defense.core.spatial import EnemyIndex, should_index


@dataclass(frozen=True)
class Point:
    x: float
    y: float


@dataclass(frozen=True)
class Entity:
    position: Point


def exact(enemies, center, radius):
    return [
        e
        for e in enemies
        if (e.position.x - center.x) ** 2 + (e.position.y - center.y) ** 2 <= radius**2
    ]


@pytest.mark.parametrize("radius", [0, 40, 80, 250, 10000])
def test_query_superset_and_order(radius):
    rng = Random(78)
    enemies = [Entity(Point(rng.randint(-100, 1000), rng.randint(-100, 700))) for _ in range(250)]
    enemies.extend([Entity(Point(0, 0)), Entity(Point(radius, 0))])
    index = EnemyIndex(enemies)
    for center in (Point(0, 0), Point(80, 80), Point(200, 300), Point(-80, -80)):
        assert exact(index.nearby(center, radius), center, radius) == exact(enemies, center, radius)


def test_order_across_cells():
    enemies = [Entity(Point(x, 0)) for x in (100, -40, 30, 100, 200, -10)]
    index = EnemyIndex(enemies)
    assert list(index.nearby(Point(0, 0), 120)) == enemies[:4] + enemies[5:]


def test_index_snapshot_rebuilt_after_movement():
    class Moving:
        position = Point(0, 0)

    enemy = Moving()
    assert enemy in EnemyIndex([enemy]).nearby(Point(0, 0), 0)
    enemy.position = Point(400, 400)
    assert enemy not in EnemyIndex([enemy]).nearby(Point(0, 0), 0)


def test_adaptive_threshold():
    assert not should_index([None] * 31, 100)
    assert not should_index([None] * 32, 1)
    assert should_index([None] * 32, 2)


@pytest.mark.parametrize("size", [0, -1, float("nan")])
def test_invalid_cell_size(size):
    with pytest.raises(ValueError):
        EnemyIndex([], size)


def test_invalid_radius():
    with pytest.raises(ValueError):
        EnemyIndex([]).nearby(Point(0, 0), -1)


def test_frame_summary_and_bounded_history():
    assert summarize([]) == (0, 0)
    assert summarize(list(range(1, 101))) == (50.5, 95)
    metrics = FrameMetrics(capacity=2)
    for value in (1, 2, 3):
        metrics.record(value, value * 2)
    assert metrics.summary() == ((2.5, 3), (5, 6))
    metrics.clear()
    assert metrics.summary() == ((0, 0), (0, 0))


def test_invalid_frame_sample_does_not_mutate():
    metrics = FrameMetrics()
    with pytest.raises(ValueError):
        metrics.record(1, float("nan"))
    assert not metrics.update_samples
