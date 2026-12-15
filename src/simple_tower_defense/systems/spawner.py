"""Spawn legacy groups or configured waves."""

from collections import deque

from simple_tower_defense import settings
from simple_tower_defense.entities.enemy import Enemy


class EnemySpawner:
    def __init__(self, waypoints, spawn_interval=settings.ENEMY_SPAWN_INTERVAL):
        if spawn_interval <= 0:
            raise ValueError("Spawn interval must be positive.")
        self.waypoints = waypoints
        self.spawn_interval = spawn_interval
        self.spawn_timer = 0.0
        self.queue = deque()

    @property
    def remaining_enemies(self):
        return len(self.queue)

    @property
    def is_active(self):
        return bool(self.queue)

    def start(self, enemy_count):
        if not self.is_active and enemy_count > 0:
            self.queue.extend({} for _ in range(enemy_count))
            self.spawn_timer = self.spawn_interval

    def start_wave(self, wave, enemy_types):
        if not self.is_active:
            self.spawn_interval = wave.interval
            self.queue.extend({**enemy_types[kind], "kind": kind} for kind in wave.enemies)
            self.spawn_timer = self.spawn_interval

    def update(self, delta_time):
        spawned = []
        if not self.is_active:
            return spawned
        self.spawn_timer += max(0.0, delta_time)
        while self.is_active and self.spawn_timer >= self.spawn_interval:
            self.spawn_timer -= self.spawn_interval
            spawned.append(Enemy(self.waypoints, **self.queue.popleft()))
        return spawned
