"""Transactional player support actions and battlefield targeting."""

import pygame

from simple_tower_defense import settings
from simple_tower_defense.core import challenges, statistics, support
from simple_tower_defense.ui.menu import Screen


class SupportActionsMixin:
    def support_toggle_button(self):
        return pygame.Rect(settings.MAP_WIDTH + 165, 85, 63, 27)

    def support_buttons(self):
        x = settings.MAP_WIDTH + 12
        return {key: pygame.Rect(x, 135 + i * 70, 216, 35) for i, key in enumerate(support.POWERS)}

    def toggle_support(self):
        self.support.panel_open = not self.support.panel_open
        self.support.aiming = False
        self.support.message = ""
        if self.support.panel_open:
            self.clear_selection()

    def support_reason(self, key):
        if self.screen_state != Screen.PLAYING or self.game_over or self.victory:
            return "Battle not active."
        if not self.wave_active:
            return "Start a wave first."
        if key == "repair" and "no_repair" in self.modifiers:
            return "Disabled by challenge."
        if self.support.points < support.POWERS[key].cost:
            return "Need more command points."
        if self.support.cooldowns[key] > 0:
            return "Ability cooling down."
        if (
            key == "repair"
            and self.lives
            >= challenges.resources(self.game_map, self.difficulty, self.modifiers)[1]
        ):
            return "Lives already full."
        if key == "overcharge" and not self.placement.towers:
            return "Build a tower first."
        if key == "freeze" and not self.support_targets():
            return "No active enemies."
        if key == "reinforce" and self.gold >= 10**9:
            return "Gold limit reached."
        return ""

    def support_targets(self):
        return [e for e in self.enemies if e.is_alive and not e.reached_exit]

    @staticmethod
    def support_on_map(position):
        return pygame.Rect(
            0, settings.HUD_HEIGHT, settings.MAP_WIDTH, settings.MAP_HEIGHT
        ).collidepoint(position)

    def use_support(self, key, position=None):
        if key not in support.POWERS:
            return False
        state = self.support
        reason = self.support_reason(key)
        if reason:
            state.message = reason
            return False
        targets = self.support_targets()
        if key == "meteor":
            if position is None:
                state.aiming = not state.aiming
                state.panel_open = True
                self.clear_selection()
                state.message = "Click a target area." if state.aiming else "Target cancelled."
                return False
            if not self.support_on_map(position):
                state.message = "Choose the battlefield."
                return False
            center = pygame.Vector2(position)
            targets = [
                e
                for e in targets
                if e.position.distance_squared_to(center) <= support.METEOR_RADIUS**2
            ]
            if not targets:
                state.message = "No enemies in that area."
                return False
        if not state.commit(key):
            return False
        state.aiming = False
        state.message = support.POWERS[key].name + " activated."
        if key == "meteor":
            damage = 0
            for enemy in targets:
                before = enemy.health
                enemy.take_damage(support.METEOR_DAMAGE)
                lost = before - enemy.health
                damage += lost
                self.effects.add("text", enemy.position, (255, 190, 100), 0.65, text=f"-{lost:g}")
            statistics.add(self.run_statistics, "damage", damage)
            self.effects.add("ring", position, (255, 151, 75), 0.5, support.METEOR_RADIUS)
            self.audio.play("explosion")
        elif key == "freeze":
            for enemy in targets:
                enemy.slow(support.FREEZE_FACTOR, support.FREEZE_DURATION)
                self.effects.add("ring", enemy.position, (140, 230, 255), 0.5, 25)
            self.audio.play("frost")
        elif key == "repair":
            cap = challenges.resources(self.game_map, self.difficulty, self.modifiers)[1]
            self.lives = min(cap, self.lives + support.REPAIR_LIVES)
            self.audio.play("upgrade")
        elif key == "reinforce":
            gold = min(
                challenges.income(support.REINFORCEMENT_GOLD, self.modifiers), 10**9 - self.gold
            )
            self.gold += gold
            statistics.add(self.run_statistics, "earned", gold)
            self.audio.play("purchase")
        elif key == "overcharge":
            self.audio.play("upgrade")
        elif key == "warp":
            self.audio.play("frost")
        return True

    def support_click(self, position):
        state = self.support
        if self.support_toggle_button().collidepoint(position):
            self.toggle_support()
            return True
        if state.panel_open:
            for key, rect in self.support_buttons().items():
                if rect.collidepoint(position):
                    self.use_support(key)
                    return True
            if self.start_wave_button.collidepoint(position):
                self.start_wave()
                return True
            if state.aiming and self.support_on_map(position):
                self.use_support("meteor", position)
            return True
        return False
