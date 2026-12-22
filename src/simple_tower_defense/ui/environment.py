"""Deterministic, cosmetic scenery and bounded ambient particles."""

import hashlib
import random
from dataclasses import dataclass
from math import sin
from types import MappingProxyType

import pygame

from simple_tower_defense import settings
from simple_tower_defense.ui.sprites import sprite

# Only registered theme IDs can select asset names.
DECORATIONS = MappingProxyType(
    {
        "grasslands": ("shrub", "stone", "flowers"),
        "woodlands": ("pine", "log", "mushrooms"),
        "desert": ("cactus", "sandstone", "scrub"),
        "frozen_highlands": ("snowpine", "ice", "snowrock"),
        "volcanic_wasteland": ("obsidian", "scorched", "cracks"),
    }
)
MAX_DECORATIONS = 52
MAX_PARTICLES = 24
# Color, horizontal drift, vertical drift, number of particles.
AMBIENCE = MappingProxyType(
    {
        "grasslands": ((195, 212, 120, 85), 8, -3, 12),
        "woodlands": ((185, 207, 112, 100), 5, -5, 18),
        "desert": ((243, 210, 151, 100), 24, 2, 20),
        "frozen_highlands": ((250, 253, 255, 150), 9, 17, 24),
        "volcanic_wasteland": ((255, 151, 72, 140), 6, -19, 22),
    }
)


@dataclass(frozen=True, slots=True)
class Decoration:
    tile: tuple[int, int]
    name: str


def decoration_names(theme_id):
    return tuple(f"decoration_{theme_id}_{kind}" for kind in DECORATIONS[theme_id])


class Environment:
    """Per-board render state; never changes placement, map data or simulation RNG."""

    def __init__(self, board):
        self.theme_id = board.theme.id
        self.size = board.tile_size
        self.width = board.columns * board.tile_size
        self.height = board.rows * board.tile_size
        identity = repr((self.theme_id, board.columns, board.rows, sorted(board.path_tiles)))
        seed = int.from_bytes(hashlib.sha256(identity.encode()).digest()[:8], "big")
        rng = random.Random(seed)
        candidates = [
            (x, y)
            for y in range(board.rows)
            for x in range(board.columns)
            if board.is_buildable((x, y))
        ]
        # Scenery occupies at most one eighth of buildable tiles. It is not an obstacle.
        count = min(MAX_DECORATIONS, len(candidates) // 8)
        names = decoration_names(self.theme_id)
        self.decorations = tuple(
            Decoration(tile, names[i % len(names)])
            for i, tile in enumerate(rng.sample(candidates, count))
        )
        self.color, self.dx, self.dy, count = AMBIENCE[self.theme_id]
        self.particles = tuple(
            (
                rng.uniform(0, self.width),
                rng.uniform(0, self.height),
                rng.uniform(0, 6.28),
                rng.choice((1, 1, 2)),
            )
            for _ in range(min(count, MAX_PARTICLES))
        )
        self.elapsed = 0.0
        self.particle_images = {}
        for radius in (1, 2):
            image = pygame.Surface((2 * radius + 1, 2 * radius + 1), pygame.SRCALPHA)
            pygame.draw.circle(image, self.color, (radius, radius), radius)
            self.particle_images[radius] = image

    def advance(self, dt):
        """Advance once per displayed gameplay frame, not once per simulation step."""
        self.elapsed += max(0.0, min(dt, 0.05))

    def draw(self, screen, occupied):
        """Draw under all units; a placed tower hides scenery until sold."""
        for item in self.decorations:
            if item.tile in occupied:
                continue
            image = sprite(item.name, self.size)
            if image is not None:
                x, y = item.tile
                screen.blit(image, (x * self.size, settings.HUD_HEIGHT + y * self.size))
        for x, y, phase, radius in self.particles:
            px = int((x + self.dx * self.elapsed + 3 * sin(self.elapsed + phase)) % self.width)
            py = int((y + self.dy * self.elapsed) % self.height)
            px = max(radius, min(self.width - radius - 1, px))
            py = max(radius, min(self.height - radius - 1, py))
            screen.blit(
                self.particle_images[radius], (px - radius, settings.HUD_HEIGHT + py - radius)
            )
