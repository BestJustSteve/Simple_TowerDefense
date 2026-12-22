"""Ordered broad-phase enemy queries; exact combat checks remain with callers."""

from collections import defaultdict
from math import floor, isfinite
from operator import itemgetter

CELL_SIZE = 80
MIN_ENEMIES = 32
MIN_CONSUMERS = 2


def should_index(enemies, consumers):
    return len(enemies) >= MIN_ENEMIES and consumers >= MIN_CONSUMERS


class EnemyIndex:
    """Snapshot positions once per combat stage, retaining original enemy order."""

    def __init__(self, enemies, cell_size=CELL_SIZE):
        if not isfinite(cell_size) or cell_size <= 0:
            raise ValueError("Cell size must be positive and finite.")
        self.cell_size = cell_size
        self.enemies = tuple(enemies)
        self.cells = defaultdict(list)
        for ordinal, enemy in enumerate(self.enemies):
            x, y = enemy.position.x, enemy.position.y
            self.cells[self.cell(x, y)].append((ordinal, enemy))

    def cell(self, x, y):
        return floor(x / self.cell_size), floor(y / self.cell_size)

    def nearby(self, position, radius):
        """Return an ordered superset of the circle, including ties and boundaries."""
        if not isfinite(radius) or radius < 0:
            raise ValueError("Query radius must be nonnegative and finite.")
        left, top = self.cell(position.x - radius, position.y - radius)
        right, bottom = self.cell(position.x + radius, position.y + radius)
        # A huge radius or dense cluster can make scanning cheaper than grid traversal.
        if (right - left + 1) * (bottom - top + 1) > max(16, len(self.cells) * 2):
            return self.enemies
        entries = []
        for y in range(top, bottom + 1):
            for x in range(left, right + 1):
                entries.extend(self.cells.get((x, y), ()))
        entries.sort(key=itemgetter(0))
        return [enemy for _, enemy in entries]
