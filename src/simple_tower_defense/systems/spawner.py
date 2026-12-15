"""Enemy spawning system."""

from simple_tower_defense import settings
from simple_tower_defense.entities.enemy import Enemy


class EnemySpawner:
    """Controls the timing and creation of enemies."""

    def __init__(
        self,
        waypoints: list[tuple[float, float]],
        spawn_interval: float = settings.ENEMY_SPAWN_INTERVAL,
    ) -> None:
        if spawn_interval <= 0:
            raise ValueError("Spawn interval must be positive.")

        self.waypoints = waypoints
        self.spawn_interval = spawn_interval
        self.spawn_timer = 0.0
        self.remaining_enemies = 0

    @property
    def is_active(self) -> bool:
        """Return whether enemies are waiting to spawn."""

        return self.remaining_enemies > 0

    def start(self, enemy_count: int) -> None:
        """Begin spawning a group of enemies."""

        if self.is_active or enemy_count <= 0:
            return

        self.remaining_enemies = enemy_count
        self.spawn_timer = self.spawn_interval

    def update(self, delta_time: float) -> list[Enemy]:
        """Create enemies when their spawn interval elapses."""

        spawned_enemies: list[Enemy] = []

        if not self.is_active:
            return spawned_enemies

        self.spawn_timer += max(0.0, delta_time)

        while self.spawn_timer >= self.spawn_interval and self.remaining_enemies > 0:
            self.spawn_timer -= self.spawn_interval

            spawned_enemies.append(Enemy(self.waypoints))

            self.remaining_enemies -= 1

        return spawned_enemies
