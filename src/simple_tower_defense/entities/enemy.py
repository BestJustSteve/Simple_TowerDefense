"""Enemy entity and movement logic."""

import pygame

from simple_tower_defense import settings


class Enemy:
    """Represents an enemy traveling along a map path."""

    def __init__(
        self,
        waypoints: list[tuple[float, float]],
        health: int = settings.ENEMY_HEALTH,
        speed: float = settings.ENEMY_SPEED,
        reward: int = settings.ENEMY_REWARD,
    ) -> None:
        if len(waypoints) < 2:
            raise ValueError("Enemy requires at least two waypoints.")

        if health <= 0 or speed <= 0:
            raise ValueError("Enemy health and speed must be positive.")

        self.waypoints = [pygame.Vector2(point) for point in waypoints]

        self.position = self.waypoints[0].copy()
        self.waypoint_index = 1

        self.max_health = health
        self.health = health
        self.speed = speed
        self.reward = reward

        self.reached_exit = False

    @property
    def is_alive(self) -> bool:
        """Return whether the enemy is still alive."""

        return self.health > 0

    def take_damage(self, damage: int) -> None:
        """Apply damage to the enemy."""

        self.health = max(0, self.health - max(0, damage))

    def update(self, delta_time: float) -> None:
        """Move the enemy toward its next waypoint."""

        if not self.is_alive or self.reached_exit:
            return

        remaining_movement = self.speed * max(0.0, delta_time)

        while remaining_movement > 0:
            target = self.waypoints[self.waypoint_index]
            direction = target - self.position
            distance = direction.length()

            if distance <= remaining_movement:
                self.position = target.copy()
                remaining_movement -= distance
                self.waypoint_index += 1

                if self.waypoint_index >= len(self.waypoints):
                    self.reached_exit = True
                    return

            else:
                self.position += direction.normalize() * remaining_movement
                break

    def draw(self, screen: pygame.Surface) -> None:
        """Render the enemy and its health bar."""

        if not self.is_alive or self.reached_exit:
            return

        x = int(self.position.x)
        y = int(self.position.y)

        pygame.draw.circle(
            screen,
            settings.ENEMY_COLOR,
            (x, y),
            settings.ENEMY_RADIUS,
        )

        bar_width = 30
        bar_height = 5
        health_ratio = self.health / self.max_health

        pygame.draw.rect(
            screen,
            settings.HEALTH_BACKGROUND_COLOR,
            (x - 15, y - 22, bar_width, bar_height),
        )

        pygame.draw.rect(
            screen,
            settings.HEALTH_COLOR,
            (
                x - 15,
                y - 22,
                int(bar_width * health_ratio),
                bar_height,
            ),
        )
