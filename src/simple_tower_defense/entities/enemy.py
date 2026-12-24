"""Enemy movement, armor, slowing and healing."""

import math

import pygame

from simple_tower_defense import settings
from simple_tower_defense.core import bosses
from simple_tower_defense.core.enemy_abilities import AbilityState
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
        ability=None,
    ):
        if len(waypoints) < 2 or health <= 0 or speed <= 0 or not 0 <= armor < 1:
            raise ValueError("Invalid enemy configuration.")
        self.waypoints = [pygame.Vector2(point) for point in waypoints]
        self.remaining_lengths = [0.0] * len(self.waypoints)
        for i in range(len(self.waypoints) - 2, -1, -1):
            distance = self.waypoints[i].distance_to(self.waypoints[i + 1])
            self.remaining_lengths[i] = self.remaining_lengths[i + 1] + distance
        self.position = self.waypoints[0].copy()
        self.waypoint_index = 1
        self.health = self.max_health = health
        self.abilities = AbilityState(ability, health)
        self.speed, self.reward, self.armor = speed, reward, armor
        self.color = color
        self.kind = kind
        self.boss_state = bosses.BossState(kind) if kind in bosses.PROFILES else None
        self.heal_rate, self.heal_range = heal_rate, heal_range
        self.reached_exit = False
        self.slow_factor = 1.0
        self.slow_remaining = 0.0

    @property
    def is_alive(self):
        return self.health > 0

    def take_damage(self, damage):
        if damage > 0 and self.is_alive and not self.reached_exit:
            reduced = max(1, math.floor(damage * (1 - self.armor)))
            self.health = max(0, self.health - self.abilities.absorb(reduced))
            if self.boss_state is not None:
                grant = self.boss_state.after_damage(self.health, self.max_health)
                self.abilities.shield += grant
                self.abilities.max_shield = max(self.abilities.max_shield, self.abilities.shield)

    def slow(self, factor, duration):
        if duration > 0 and 0 < factor < 1:
            factor = self.abilities.adjust_slow(factor)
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

    def update(self, delta_time, movement_multiplier=1.0):
        if not self.is_alive or self.reached_exit:
            return
        dt = max(0.0, delta_time)
        self.health = self.abilities.regenerate(self.health, self.max_health, dt)
        slowed = min(dt, self.slow_remaining)
        speed = self.speed * self.abilities.speed_multiplier(self.health, self.max_health)
        if self.boss_state is not None:
            speed *= self.boss_state.speed_multiplier
        movement = speed * movement_multiplier * (slowed * self.slow_factor + dt - slowed)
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

    @property
    def remaining_distance(self):
        if self.reached_exit or self.waypoint_index >= len(self.waypoints):
            return 0.0
        return (
            self.position.distance_to(self.waypoints[self.waypoint_index])
            + self.remaining_lengths[self.waypoint_index]
        )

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
        state = self.abilities
        if state.shield > 0:
            pygame.draw.rect(screen, (32, 48, 63), (x - 15, y - 27, 30, 3))
            width = max(1, int(30 * state.shield / state.max_shield))
            pygame.draw.rect(screen, (85, 192, 255), (x - 15, y - 27, width, 3))
        if state.profile.slow_resistance:
            pygame.draw.circle(screen, (100, 200, 250), (x + 17, y - 19), 3)
        if state.profile.regen_fraction:
            color = (112, 225, 135) if state.regen_wait == 0 else (92, 135, 98)
            pygame.draw.circle(screen, color, (x + 17, y - 19), 3)
        if state.profile.heavy_hit_threshold:
            # Bracket marks identify the heavy-hit resistance, even without artwork.
            pygame.draw.line(screen, (238, 194, 98), (x - 18, y - 8), (x - 18, y + 8), 2)
            pygame.draw.line(screen, (238, 194, 98), (x + 18, y - 8), (x + 18, y + 8), 2)
        if state.profile.evade_every:
            # Three pips: two bright pips mean the next hit will be evaded.
            for i in range(state.profile.evade_every):
                color = (172, 236, 252) if i < state.hit_cycle else (88, 129, 160)
                pygame.draw.circle(screen, color, (x - 7 + i * 7, y + 17), 2)
        if self.boss_state is not None:
            colors = ((125, 195, 220), (238, 195, 91), (240, 115, 88))
            pygame.draw.circle(screen, colors[self.boss_state.phase], (x, y), 19, 2)
        if state.is_enraged(self.health, self.max_health):
            pygame.draw.circle(screen, (249, 132, 67), (x, y), 18, 2)
