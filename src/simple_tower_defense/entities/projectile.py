"""Homing projectiles and special impact effects."""

import pygame

from simple_tower_defense import settings


class Projectile:
    def __init__(self, position, target, damage, speed, config=None):
        if damage <= 0 or speed <= 0:
            raise ValueError("Invalid projectile damage or speed.")
        self.position = pygame.Vector2(position)
        self.target, self.damage, self.speed = target, damage, speed
        self.config = config
        self.active = True

    def impact(self, enemies):
        self.target.take_damage(self.damage)
        config = self.config
        if config is None:
            return
        self.target.slow(config.slow_factor, config.slow_duration)
        candidates = [
            e for e in enemies if e is not self.target and e.is_alive and not e.reached_exit
        ]
        if config.splash_radius:
            for enemy in candidates:
                if enemy.position.distance_to(self.target.position) <= config.splash_radius:
                    enemy.take_damage(self.damage)
        current = self.target
        for _ in range(config.chain_targets - 1):
            nearby = [
                e
                for e in candidates
                if e.position.distance_to(current.position) <= config.chain_range
            ]
            if not nearby:
                break
            current = min(nearby, key=lambda e: e.position.distance_squared_to(current.position))
            candidates.remove(current)
            current.take_damage(self.damage)

    def update(self, delta_time, enemies=()):
        if not self.active:
            return
        if not self.target.is_alive or self.target.reached_exit:
            self.active = False
            return
        direction = self.target.position - self.position
        movement = self.speed * max(0.0, delta_time)
        if direction.length() <= movement:
            self.position = self.target.position.copy()
            self.impact(enemies)
            self.active = False
        else:
            self.position += direction.normalize() * movement

    def draw(self, screen):
        if self.active:
            color = self.config.color if self.config else settings.PROJECTILE_COLOR
            pygame.draw.circle(
                screen,
                color,
                (int(self.position.x), int(self.position.y)),
                settings.PROJECTILE_RADIUS,
            )
