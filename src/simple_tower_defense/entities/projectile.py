"""Projectile movement and damage handling."""

import pygame

from simple_tower_defense import settings
from simple_tower_defense.entities.enemy import Enemy


class Projectile:
    """Represents a projectile traveling toward an enemy."""

    def __init__(
        self,
        position: tuple[float, float] | pygame.Vector2,
        target: Enemy,
        damage: int,
        speed: float,
    ) -> None:
        if damage <= 0 or speed <= 0:
            raise ValueError("Projectile damage and speed must be positive.")

        self.position = pygame.Vector2(position)
        self.target = target
        self.damage = damage
        self.speed = speed
        self.active = True

    def update(self, delta_time: float) -> None:
        """Move toward the target and apply damage on impact."""

        if not self.active:
            return

        if not self.target.is_alive or self.target.reached_exit:
            self.active = False
            return

        direction = self.target.position - self.position
        distance = direction.length()

        movement = self.speed * max(0.0, delta_time)

        if distance <= movement:
            self.position = self.target.position.copy()

            self.target.take_damage(self.damage)
            self.active = False

        elif distance > 0:
            self.position += direction.normalize() * movement

    def draw(self, screen: pygame.Surface) -> None:
        """Render an active projectile."""

        if not self.active:
            return

        pygame.draw.circle(
            screen,
            settings.PROJECTILE_COLOR,
            (int(self.position.x), int(self.position.y)),
            settings.PROJECTILE_RADIUS,
        )
