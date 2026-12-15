"""Tower targeting, firing, and rendering."""

import pygame

from simple_tower_defense import settings
from simple_tower_defense.core.tower_config import TowerConfig
from simple_tower_defense.entities.enemy import Enemy
from simple_tower_defense.entities.projectile import Projectile


class Tower:
    """Represents a defensive tower placed on the map."""

    def __init__(
        self,
        grid_position: tuple[int, int],
        position: tuple[float, float],
        config: TowerConfig,
    ) -> None:
        self.grid_position = grid_position
        self.position = pygame.Vector2(position)
        self.config = config

        self.cooldown_remaining = 0.0
        self.target: Enemy | None = None
        self.direction = pygame.Vector2(0, -1)

    def is_in_range(self, enemy: Enemy) -> bool:
        """Determine whether an enemy is within attack range."""

        return self.position.distance_squared_to(enemy.position) <= self.config.range**2

    @staticmethod
    def target_priority(enemy: Enemy) -> tuple[int, float]:
        """Prioritize enemies furthest along the shared path."""

        target = enemy.waypoints[enemy.waypoint_index]
        distance_remaining = enemy.position.distance_to(target)

        return (
            enemy.waypoint_index,
            -distance_remaining,
        )

    def acquire_target(
        self,
        enemies: list[Enemy],
    ) -> Enemy | None:
        """Select the leading valid enemy within range."""

        candidates = [
            enemy
            for enemy in enemies
            if enemy.is_alive and not enemy.reached_exit and self.is_in_range(enemy)
        ]

        return max(
            candidates,
            key=self.target_priority,
            default=None,
        )

    def update(
        self,
        delta_time: float,
        enemies: list[Enemy],
    ) -> Projectile | None:
        """Update the tower and fire when ready."""

        self.cooldown_remaining = max(
            0.0,
            self.cooldown_remaining - max(0.0, delta_time),
        )

        self.target = self.acquire_target(enemies)

        if self.target is None:
            return None

        direction = self.target.position - self.position

        if direction.length_squared() > 0:
            self.direction = direction.normalize()

        if self.cooldown_remaining > 0:
            return None

        self.cooldown_remaining = self.config.cooldown

        return Projectile(
            position=self.position,
            target=self.target,
            damage=self.config.damage,
            speed=self.config.projectile_speed,
        )

    def draw_range(self, screen: pygame.Surface) -> None:
        """Render the tower's attack range."""

        radius = int(self.config.range)
        diameter = radius * 2 + 2

        overlay = pygame.Surface(
            (diameter, diameter),
            pygame.SRCALPHA,
        )

        center = (radius + 1, radius + 1)

        pygame.draw.circle(
            overlay,
            (*settings.TOWER_RANGE_COLOR, settings.TOWER_RANGE_ALPHA),
            center,
            radius,
        )

        pygame.draw.circle(
            overlay,
            (*settings.TOWER_RANGE_COLOR, 160),
            center,
            radius,
            1,
        )

        screen.blit(
            overlay,
            (
                int(self.position.x) - radius - 1,
                int(self.position.y) - radius - 1,
            ),
        )

    def draw(self, screen: pygame.Surface) -> None:
        """Render the tower body and rotating barrel."""

        center = (
            int(self.position.x),
            int(self.position.y),
        )

        rect = pygame.Rect(
            0,
            0,
            settings.TOWER_SIZE,
            settings.TOWER_SIZE,
        )

        rect.center = center

        pygame.draw.rect(
            screen,
            self.config.color,
            rect,
            border_radius=5,
        )

        pygame.draw.rect(
            screen,
            settings.TOWER_BORDER_COLOR,
            rect,
            width=2,
            border_radius=5,
        )

        barrel_end = self.position + self.direction * 20

        pygame.draw.line(
            screen,
            settings.TOWER_BARREL_COLOR,
            center,
            (int(barrel_end.x), int(barrel_end.y)),
            width=6,
        )

        pygame.draw.circle(
            screen,
            settings.TOWER_BORDER_COLOR,
            center,
            6,
        )
