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
        self.synergy = None
        self.active = True
        self.visual_hits = []
        self.trail = []

    def hit(self, enemy):
        before = enemy.health
        damage = self.damage if self.synergy is None else self.synergy.damage(self.damage, enemy)
        enemy.take_damage(damage)
        self.visual_hits.append((enemy.position.copy(), before - enemy.health))

    def impact(self, enemies):
        self.hit(self.target)
        config = self.config
        if config is None:
            return
        self.target.slow(config.slow_factor, config.slow_duration)
        if not config.splash_radius and config.chain_targets <= 1:
            return
        candidates = [
            e for e in enemies if e is not self.target and e.is_alive and not e.reached_exit
        ]
        if config.splash_radius:
            for enemy in candidates:
                if enemy.position.distance_to(self.target.position) <= config.splash_radius:
                    self.hit(enemy)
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
            self.hit(current)

    def update(self, delta_time, enemies=()):
        if not self.active:
            return
        if not self.target.is_alive or self.target.reached_exit:
            self.active = False
            return
        self.trail.append(self.position.copy())
        self.trail = self.trail[-6:]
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
            if len(self.trail) > 1:
                pygame.draw.lines(screen, (180, 170, 125), False, self.trail + [self.position], 2)
            color = self.config.color if self.config else settings.PROJECTILE_COLOR
            pygame.draw.circle(
                screen,
                color,
                (int(self.position.x), int(self.position.y)),
                settings.PROJECTILE_RADIUS,
            )
