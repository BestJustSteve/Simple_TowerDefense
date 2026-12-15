"""Enemy movement, armor, slowing and healing."""

import math

import pygame

from simple_tower_defense import settings
from simple_tower_defense.ui.sprites import draw_enemy_sprite


class Enemy:
    def __init__(
        self,
        waypoints,
        health=settings.ENEMY_HEALTH,
        speed=settings.ENEMY_SPEED,
        reward=settings.ENEMY_REWARD,
        armor=0.0,
        color=settings.ENEMY_COLOR,
        heal_rate=0.0,
        heal_range=0.0,
        kind="grunt",
    ):
        if len(waypoints) < 2 or health <= 0 or speed <= 0 or not 0 <= armor < 1:
            raise ValueError("Invalid enemy configuration.")
        self.waypoints = [pygame.Vector2(point) for point in waypoints]
        self.position = self.waypoints[0].copy()
        self.waypoint_index = 1
        self.health = self.max_health = health
        self.speed, self.reward, self.armor = speed, reward, armor
        self.color = color
        self.kind = kind
        self.heal_rate, self.heal_range = heal_rate, heal_range
        self.reached_exit = False
        self.slow_factor = 1.0
        self.slow_remaining = 0.0

    @property
    def is_alive(self):
        return self.health > 0

    def take_damage(self, damage):
        if damage > 0:
            self.health = max(0, self.health - max(1, math.floor(damage * (1 - self.armor))))

    def slow(self, factor, duration):
        if duration > 0 and 0 < factor < 1:
            self.slow_factor = min(self.slow_factor, factor)
            self.slow_remaining = max(self.slow_remaining, duration)

    def heal_allies(self, enemies, delta_time):
        if not self.is_alive or self.reached_exit or self.heal_rate <= 0:
            return
        for enemy in enemies:
            if (
                enemy is not self
                and enemy.is_alive
                and not enemy.reached_exit
                and self.position.distance_to(enemy.position) <= self.heal_range
            ):
                enemy.health = min(enemy.max_health, enemy.health + self.heal_rate * delta_time)

    def update(self, delta_time):
        if not self.is_alive or self.reached_exit:
            return
        dt = max(0.0, delta_time)
        slowed = min(dt, self.slow_remaining)
        movement = self.speed * (slowed * self.slow_factor + dt - slowed)
        self.slow_remaining = max(0.0, self.slow_remaining - dt)
        if not self.slow_remaining:
            self.slow_factor = 1.0
        while movement > 0:
            target = self.waypoints[self.waypoint_index]
            direction = target - self.position
            distance = direction.length()
            if distance <= movement:
                self.position = target.copy()
                movement -= distance
                self.waypoint_index += 1
                if self.waypoint_index == len(self.waypoints):
                    self.reached_exit = True
                    return
            else:
                self.position += direction.normalize() * movement
                break

    def draw(self, screen):
        if not self.is_alive or self.reached_exit:
            return
        x, y = int(self.position.x), int(self.position.y)
        if not draw_enemy_sprite(screen, self):
            pygame.draw.circle(screen, self.color, (x, y), settings.ENEMY_RADIUS)
        if self.slow_remaining:
            pygame.draw.circle(screen, (160, 230, 255), (x, y), settings.ENEMY_RADIUS + 2, 2)
        pygame.draw.rect(screen, settings.HEALTH_BACKGROUND_COLOR, (x - 15, y - 22, 30, 5))
        pygame.draw.rect(
            screen,
            settings.HEALTH_COLOR,
            (x - 15, y - 22, int(30 * self.health / self.max_health), 5),
        )
