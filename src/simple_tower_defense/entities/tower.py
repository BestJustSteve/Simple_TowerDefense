"""Tower targeting, upgrade economy and rendering."""

import math

import pygame

from simple_tower_defense import settings
from simple_tower_defense.core import specializations
from simple_tower_defense.entities.projectile import Projectile
from simple_tower_defense.ui.sprites import draw_tower_sprite

TARGETING = ("First", "Last", "Closest", "Strongest", "Weakest")


class Tower:
    def __init__(self, grid_position, position, config):
        self.grid_position = grid_position
        self.position = pygame.Vector2(position)
        self.config = config
        self.level = 1
        self.specialization = None
        self.targeting = "First"
        self.invested = config.cost
        self.cooldown_remaining = 0.0
        self.target = None
        self.direction = pygame.Vector2(0, -1)

    @property
    def damage(self):
        base = self.config.damage * (1, 1.5, 2)[self.level - 1]
        return math.floor(base * self.specialization_profile.damage + 0.5)

    @property
    def range(self):
        base = self.config.range * (1, 1.1, 1.2)[self.level - 1]
        return base * self.specialization_profile.range

    @property
    def cooldown(self):
        base = self.config.cooldown * (1, 0.9, 0.8)[self.level - 1]
        return base * self.specialization_profile.cooldown

    @property
    def upgrade_cost(self):
        return (
            math.ceil(self.config.cost * 0.75)
            if self.level == 1
            else (self.config.cost if self.level == 2 else None)
        )

    @property
    def sell_value(self):
        return self.invested * 70 // 100

    def upgrade(self, available_gold):
        cost = self.upgrade_cost
        if cost is None or available_gold < cost:
            return 0
        self.invested += cost
        self.level += 1
        return cost

    @property
    def specialization_profile(self):
        if self.specialization is None:
            return specializations.NEUTRAL
        return (
            specializations.lookup(self.config.id, self.specialization) or specializations.NEUTRAL
        )

    @property
    def specialization_cost(self):
        if self.level != 3 or self.specialization is not None:
            return None
        if self.config.id not in specializations.SPECIALIZATIONS:
            return None
        return math.ceil(self.config.cost * 0.75)

    def specialize(self, branch, available_gold):
        cost = self.specialization_cost
        if cost is None or available_gold < cost:
            return 0
        if specializations.lookup(self.config.id, branch) is None:
            return 0
        self.specialization = branch
        self.invested += cost
        return cost

    def is_in_range(self, enemy):
        return self.position.distance_squared_to(enemy.position) <= self.range**2

    @staticmethod
    def target_priority(enemy):
        return (
            enemy.waypoint_index,
            -enemy.position.distance_to(enemy.waypoints[enemy.waypoint_index]),
        )

    def acquire_target(self, enemies):
        candidates = [
            e for e in enemies if e.is_alive and not e.reached_exit and self.is_in_range(e)
        ]
        if self.targeting == "Last":
            return min(candidates, key=self.target_priority, default=None)
        if self.targeting == "Closest":
            return min(
                candidates,
                key=lambda e: self.position.distance_squared_to(e.position),
                default=None,
            )
        if self.targeting == "Strongest":
            return max(candidates, key=lambda e: e.health, default=None)
        if self.targeting == "Weakest":
            return min(candidates, key=lambda e: e.health, default=None)
        return max(candidates, key=self.target_priority, default=None)

    def cycle_targeting(self):
        self.targeting = TARGETING[(TARGETING.index(self.targeting) + 1) % len(TARGETING)]

    def update(self, delta_time, enemies):
        self.cooldown_remaining = max(0.0, self.cooldown_remaining - max(0.0, delta_time))
        self.target = self.acquire_target(enemies)
        if self.target is None:
            return None
        direction = self.target.position - self.position
        if direction.length_squared():
            self.direction = direction.normalize()
        if self.cooldown_remaining > 0:
            return None
        self.cooldown_remaining = self.cooldown
        return Projectile(
            self.position, self.target, self.damage, self.config.projectile_speed, self.config
        )

    def draw_range(self, screen):
        radius = int(self.range)
        overlay = pygame.Surface((2 * radius + 2, 2 * radius + 2), pygame.SRCALPHA)
        pygame.draw.circle(
            overlay,
            (*settings.TOWER_RANGE_COLOR, settings.TOWER_RANGE_ALPHA),
            (radius + 1, radius + 1),
            radius,
        )
        pygame.draw.circle(
            overlay, (*settings.TOWER_RANGE_COLOR, 160), (radius + 1, radius + 1), radius, 1
        )
        screen.blit(overlay, (int(self.position.x) - radius - 1, int(self.position.y) - radius - 1))

    def draw(self, screen):
        center = (int(self.position.x), int(self.position.y))
        if draw_tower_sprite(screen, self):
            for i in range(self.level):
                pygame.draw.circle(
                    screen, settings.GOLD_COLOR, (center[0] - 8 + i * 8, center[1] + 9), 2
                )
            return
        rect = pygame.Rect(0, 0, settings.TOWER_SIZE, settings.TOWER_SIZE)
        rect.center = center
        pygame.draw.rect(screen, self.config.color, rect, border_radius=5)
        pygame.draw.rect(screen, settings.TOWER_BORDER_COLOR, rect, 2, border_radius=5)
        end = self.position + self.direction * 20
        pygame.draw.line(screen, settings.TOWER_BARREL_COLOR, center, (int(end.x), int(end.y)), 6)
        for i in range(self.level):
            pygame.draw.circle(
                screen, settings.GOLD_COLOR, (center[0] - 8 + i * 8, center[1] + 9), 2
            )
