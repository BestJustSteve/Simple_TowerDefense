"""CombatMixin extracted from Game without changing gameplay."""

from simple_tower_defense import settings
from simple_tower_defense.core import (
    challenges,
    difficulty,
    endless,
    enemy_abilities,
    statistics,
    support,
    synergies,
)
from simple_tower_defense.core.spatial import EnemyIndex, should_index


class CombatMixin:
    def start_wave(self):
        if not (self.wave_active or self.game_over or self.victory):
            if self.game_mode == "Endless":
                interval = difficulty.PROFILES[self.difficulty][4]
                wave = endless.generate_wave(
                    self.wave, interval * challenges.interval_scale(self.modifiers)
                )
                enemies = endless.scale_health(self.enemy_types, self.wave)
            else:
                wave = self.waves[self.wave - 1]
                enemies = self.enemy_types
            advanced = enemy_abilities.configure_wave(enemies, self.wave)
            self.spawner.start_wave(wave, advanced)
            self.wave_active = True
            self.audio.play("wave")

    def update_enemies(self, delta_time):
        self.enemies.extend(self.spawner.update(delta_time))
        warp = self.support.active_time("warp", delta_time) if self.wave_active else 0
        multiplier = 1 - (1 - support.WARP_RATE) * warp / delta_time if delta_time > 0 else 1
        for enemy in self.enemies:
            before = enemy.position.copy()
            if warp:
                enemy.update(delta_time, multiplier)
            else:
                enemy.update(delta_time)
            enemy.walk_distance = getattr(enemy, "walk_distance", 0.0) + before.distance_to(
                enemy.position
            )
        healers = [e for e in self.enemies if e.heal_rate > 0]
        index = EnemyIndex(self.enemies) if should_index(self.enemies, len(healers)) else None
        for enemy in healers:
            candidates = (
                self.enemies if index is None else index.nearby(enemy.position, enemy.heal_range)
            )
            enemy.heal_allies(candidates, max(0.0, delta_time))

    def update_towers(self, delta_time):
        index = None
        if should_index(self.enemies, len(self.placement.towers)):
            index = EnemyIndex(self.enemies)
        overcharge = self.support.active_time("overcharge", delta_time) if self.wave_active else 0
        firing_dt = delta_time + overcharge * (support.OVERCHARGE_RATE - 1)
        for tower in self.placement.towers.values():
            tower.recoil = max(0.0, getattr(tower, "recoil", 0.0) - delta_time)
            candidates = (
                self.enemies if index is None else index.nearby(tower.position, tower.range)
            )
            projectile = tower.update(firing_dt, candidates)
            if projectile is not None:
                projectile.synergy = synergies.find(tower, self.placement.towers)
                self.projectiles.append(projectile)
                statistics.add(self.run_statistics, "shots", tower=tower.config.id)
                self.audio.play(tower.config.id)
                tower.recoil = 0.12
                self.effects.add(
                    "burst", tower.position + tower.direction * 18, tower.config.color, 0.12, 12
                )

    def update_projectiles(self, delta_time):
        for projectile in self.projectiles:
            projectile.update(delta_time, self.enemies)
            if projectile.visual_hits:
                self.effects.impact(projectile)
                tower_id = projectile.config.id if projectile.config else None
                damage = sum(max(0, hit[1]) for hit in projectile.visual_hits)
                statistics.add(self.run_statistics, "damage", damage, tower_id)
                if projectile.config and projectile.config.splash_radius > 0:
                    self.audio.play("explosion")
                projectile.visual_hits.clear()
        self.projectiles = [p for p in self.projectiles if p.active]

    def resolve_enemies(self):
        remaining = []
        for enemy in self.enemies:
            if not enemy.is_alive:
                reward = challenges.income(enemy.reward, self.modifiers)
                self.gold += reward
                self.kills += 1
                statistics.add(self.run_statistics, "kills")
                statistics.add(self.run_statistics, "earned", reward)
                self.audio.play("enemy_down")
                self.effects.add("burst", enemy.position, enemy.color, 0.5, 30)
                self.effects.add(
                    "text", enemy.position, settings.GOLD_COLOR, 0.9, text=f"+{reward}g"
                )
            elif enemy.reached_exit:
                self.lives = max(0, self.lives - 1)
            else:
                remaining.append(enemy)
        self.enemies = remaining

    def update_wave(self):
        if self.lives <= 0:
            self.support.finish_wave(False)
            self.game_over = True
            self.wave_active = False
            self.clear_selection()
        elif self.wave_active and not self.spawner.is_active and not self.enemies:
            self.wave_active = False
            self.support.finish_wave(False)
            bonus = challenges.income(difficulty.PROFILES[self.difficulty][5], self.modifiers)
            self.gold += bonus
            statistics.add(self.run_statistics, "waves")
            statistics.add(self.run_statistics, "earned", bonus)
            if self.game_mode != "Endless" and self.wave == len(self.waves):
                self.victory = True
                self.clear_selection()
            elif self.wave >= endless.MAX_WAVE:
                self.game_over = True
                self.clear_selection()
            else:
                self.support.finish_wave(True)
                self.wave += 1
                self.save_checkpoint()
