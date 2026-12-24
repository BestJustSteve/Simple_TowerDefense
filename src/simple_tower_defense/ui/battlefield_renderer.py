"""BattlefieldRendererMixin extracted from Game without changing gameplay."""

import pygame

from simple_tower_defense import settings
from simple_tower_defense.core import bosses, specializations, support, synergies
from simple_tower_defense.entities.tower import Tower
from simple_tower_defense.ui.battlefield_style import draw_styled_button
from simple_tower_defense.ui.menu import Screen
from simple_tower_defense.ui.performance_overlay import draw_performance
from simple_tower_defense.ui.sprites import draw_terrain


class BattlefieldRendererMixin:
    def draw_text(self, text, position, color=settings.TEXT_COLOR, small=False):
        self.screen.blit(
            (self.small_font if small else self.font).render(text, True, color), position
        )

    def wave_label(self):
        if self.game_mode == "Endless":
            return str(self.wave)
        return f"{self.wave}/{len(self.waves)}"

    def draw_hud(self):
        pygame.draw.rect(self.screen, settings.HUD_COLOR, (0, 0, settings.SCREEN_WIDTH, 80))
        for x, text in [
            (25, f"Gold: {self.gold}"),
            (200, f"Lives: {self.lives}"),
            (375, f"Wave: {self.wave_label()}"),
            (550, f"FPS: {self.clock.get_fps():.0f}"),
            (725, f"Towers: {len(self.placement.towers)}"),
        ]:
            if x != 550 or self.show_fps:
                self.draw_text(
                    text, (x, 30), settings.GOLD_COLOR if x == 25 else settings.TEXT_COLOR
                )
        self.draw_button(self.menu.speed_button, f"Speed: {self.speed}x (F)")
        self.draw_button(self.menu.pause_button, "Pause (P)")
        self.draw_boss_hud()

    def draw_boss_hud(self):
        active = bosses.active_bosses(self.enemies)
        if not active:
            return
        boss = active[0]
        color = (245, 187, 104)
        self.draw_text(
            f"{boss.kind.title()} | {bosses.phase_label(boss)} | Bosses: {len(active)}",
            (25, 55),
            color,
            small=True,
        )
        # Compact numeric display also fits the maximum supported Endless wave.
        hp = f"{boss.health:.3g}/{boss.max_health:.3g} HP"
        self.draw_text(hp, (395, 55), small=True)
        pygame.draw.rect(self.screen, (60, 65, 75), (625, 58, 265, 9))
        width = int(265 * boss.health / boss.max_health)
        pygame.draw.rect(self.screen, (218, 91, 84), (625, 58, max(1, width), 9))
        if boss.abilities.shield:
            shield = int(265 * boss.abilities.shield / boss.abilities.max_shield)
            pygame.draw.rect(self.screen, (90, 182, 247), (625, 69, max(1, shield), 4))

    def draw_button(self, rect, label, enabled=True, selected=False):
        draw_styled_button(self.screen, self.small_font, rect, label, enabled, selected)

    def draw_sidebar(self):
        x = settings.MAP_WIDTH + 12
        pygame.draw.rect(
            self.screen,
            settings.SIDEBAR_COLOR,
            (settings.MAP_WIDTH, 80, settings.SIDEBAR_WIDTH, settings.MAP_HEIGHT),
        )
        self.draw_button(
            self.support_toggle_button(),
            f"B: {self.support.points}CP",
            selected=self.support.panel_open,
        )
        if self.support.panel_open:
            self.draw_support_panel()
            return
        self.draw_text("Build Towers", (x, 90))
        for i, (key, button) in enumerate(self.tower_buttons.items(), 1):
            config = self.tower_configs[key]
            self.draw_button(
                button,
                (
                    f"{i}. {config.name} | {config.cost}"
                    if self.tower_available(key)
                    else f"{i}. {config.name} (Locked)"
                ),
                self.tower_available(key) and self.gold >= config.cost,
                self.selected_config == config,
            )
        tower = self.selected_tower
        config = tower.config if tower else self.selected_config
        if config:
            self.draw_text(f"{config.name} L{tower.level if tower else 1}", (x, 382), small=True)
            self.draw_text(
                f"Damage: {tower.damage if tower else config.damage}", (x, 405), small=True
            )
            self.draw_text(
                f"Range: {tower.range if tower else config.range:g} px", (x, 428), small=True
            )
            self.draw_text(
                f"Cooldown: {tower.cooldown if tower else config.cooldown:.2f}s",
                (x, 451),
                small=True,
            )
        else:
            self.draw_text("Select a tower to inspect", (x, 390), small=True)
        cost = self.available_upgrade_cost(tower)
        upgrade = f"Upgrade (U): {cost} gold" if cost else "Upgrade (U)"
        if tower and cost is None:
            upgrade = "Challenge max L2" if "specialist" in self.modifiers else "Maximum level"
        choices = self.specialization_buttons()
        if choices:
            self.draw_text(f"Specialize: {tower.specialization_cost}g each", (x, 474), small=True)
            for (rect, branch), key in zip(choices, ("Y", "H"), strict=True):
                profile = specializations.lookup(tower.config.id, branch)
                self.draw_button(
                    rect, f"{key}: {profile.name}", self.gold >= tower.specialization_cost
                )
                if rect.collidepoint(self.display.mouse_position()):
                    pygame.draw.rect(
                        self.screen, settings.SIDEBAR_COLOR, (x, 404, self.upgrade_button.width, 68)
                    )
                    damage = int(tower.damage * profile.damage + 0.5)
                    self.draw_text(f"Damage: {tower.damage} > {damage}", (x, 405), small=True)
                    self.draw_text(
                        f"Range: {tower.range:g} > {tower.range * profile.range:g}",
                        (x, 428),
                        small=True,
                    )
                    projected_cooldown = tower.cooldown * profile.cooldown
                    self.draw_text(
                        f"Cooldown: {tower.cooldown:.2f} > {projected_cooldown:.2f}s",
                        (x, 451),
                        small=True,
                    )
        else:
            if tower and tower.specialization is not None:
                self.draw_text(f"Path: {tower.specialization_profile.name}", (x, 474), small=True)
            self.draw_button(self.upgrade_button, upgrade, cost is not None and self.gold >= cost)
        self.draw_button(
            self.sell_button,
            f"Sell (S): {tower.sell_value} gold" if tower else "Sell (S)",
            tower is not None,
        )
        self.draw_text(
            f"Enemies: {len(self.enemies)} | Pending: {self.spawner.remaining_enemies}",
            (x, 579),
            small=True,
        )
        mode = tower.targeting if tower else "Select tower"
        self.draw_text(f"T: {mode}", (x, 604), small=True)
        challenge = f" | C{len(self.modifiers)}" if self.modifiers else ""
        self.draw_text(f"{self.difficulty} | {self.game_mode}{challenge}", (x, 629), small=True)
        if tower:
            link = synergies.find(tower, self.placement.towers)
            self.draw_text(
                f"Link: {link.label}" if link else "Link: None",
                (x, 647),
                synergies.LINK_COLOR if link else settings.TEXT_COLOR,
                small=True,
            )
        label = (
            "Victory"
            if self.victory
            else "Game Over"
            if self.game_over
            else ("Wave Active" if self.wave_active else "Start Wave")
        )
        self.draw_button(
            self.start_wave_button, label, not (self.wave_active or self.game_over or self.victory)
        )

    def draw_support_panel(self):
        x = settings.MAP_WIDTH + 12
        state = self.support
        self.draw_text("Support Powers", (x, 90))
        self.draw_text(f"Command points: {state.points}/{support.MAX_POINTS}", (x, 113), small=True)
        for key, rect in self.support_buttons().items():
            power = support.POWERS[key]
            reason = self.support_reason(key)
            self.draw_button(
                rect,
                f"{power.key}: {power.name} | {power.cost}",
                not reason,
                key == "meteor" and state.aiming,
            )
            self.draw_text(power.description, (x + 4, rect.bottom + 2), small=True)
            remaining = state.remaining.get(key, 0)
            timer = (
                f"Cooldown {state.cooldowns[key]:.1f}s"
                if state.cooldowns[key]
                else (reason or "Ready")
            )
            if remaining:
                timer += f" | Active {remaining:.1f}s"
            self.draw_text(timer, (x + 4, rect.bottom + 18), (160, 209, 224), small=True)
        self.draw_text("B: return to towers", (x, 566), small=True)
        if state.aiming:
            self.draw_text("Click target / right-click cancel", (x, 588), small=True)
        # Clip the status to the sidebar; wrap words rather than covering the map.
        words = state.message.split()
        line, y = "", 617
        for word in words:
            proposed = f"{line} {word}".strip()
            if self.small_font.size(proposed)[0] > 216 and line:
                self.draw_text(line, (x, y), small=True)
                y += 17
                line = word
            else:
                line = proposed
        if line and y <= 645:
            self.draw_text(line, (x, y), small=True)
        label = (
            "Victory"
            if self.victory
            else "Game Over"
            if self.game_over
            else "Wave Active"
            if self.wave_active
            else "Start Wave"
        )
        self.draw_button(
            self.start_wave_button, label, not (self.wave_active or self.game_over or self.victory)
        )

    def draw_synergy_markers(self):
        for tower in self.placement.towers.values():
            if synergies.find(tower, self.placement.towers):
                x, y = tower.position
                x, y = int(x) + 13, int(y) - 13
                points = [(x, y - 4), (x + 4, y), (x, y + 4), (x - 4, y)]
                pygame.draw.polygon(self.screen, synergies.LINK_COLOR, points)
                pygame.draw.polygon(self.screen, (22, 48, 46), points, 1)

    def draw_support_effects(self):
        state = self.support
        if state.remaining["overcharge"]:
            for tower in self.placement.towers.values():
                pygame.draw.circle(self.screen, (248, 199, 94), tower.position, 21, 2)
        if state.remaining["warp"]:
            for enemy in self.support_targets():
                pygame.draw.circle(self.screen, (155, 111, 230), enemy.position, 20, 1)
        if state.aiming and self.screen_state == Screen.PLAYING:
            point = self.display.mouse_position()
            if self.support_on_map(point):
                pygame.draw.circle(self.screen, (255, 172, 88), point, support.METEOR_RADIUS, 2)
                pygame.draw.circle(self.screen, (255, 172, 88), point, 4, 1)

    def draw_placement_preview(self):
        if self.selected_config is None:
            return
        grid = self.game_map.pixel_to_grid(self.display.mouse_position())
        x, y = grid
        if not (0 <= x < self.game_map.columns and 0 <= y < self.game_map.rows):
            return
        valid = self.placement.can_place(grid, self.selected_config, self.gold)
        size = self.game_map.tile_size
        rect = pygame.Rect(x * size, settings.HUD_HEIGHT + y * size, size, size)
        pygame.draw.rect(
            self.screen,
            settings.VALID_PLACEMENT_COLOR if valid else settings.INVALID_PLACEMENT_COLOR,
            rect,
            2,
        )
        if valid:
            preview = Tower(grid, self.game_map.grid_to_pixel(grid), self.selected_config)
            preview.draw_range(self.screen)
            preview.draw(self.screen)

    def render(self):
        if self.screen_state == Screen.STATISTICS:
            self.statistics_screen.draw()
            self.display.present()
            return
        if self.screen_state == Screen.EDITOR:
            self.editor.draw()
            self.display.present()
            return
        self.screen.fill(settings.BACKGROUND_COLOR)
        self.terrain_cache.draw(self.screen, self.game_map, draw_terrain)
        self.screen.set_clip(pygame.Rect(0, 80, settings.MAP_WIDTH, settings.MAP_HEIGHT))
        self.environment.draw(self.screen, self.placement.towers)
        if self.selected_tower:
            self.selected_tower.draw_range(self.screen)
        for entity in [*self.placement.towers.values(), *self.enemies, *self.projectiles]:
            entity.draw(self.screen)
        self.effects.draw(self.screen, self.small_font)
        self.draw_support_effects()
        self.draw_synergy_markers()
        if self.screen_state == Screen.PLAYING and not (self.game_over or self.victory):
            self.draw_placement_preview()
        self.screen.set_clip(None)
        self.draw_hud()
        self.draw_sidebar()
        if self.screen_state == Screen.PLAYING and self.performance_enabled:
            draw_performance(self)
        self.menu.draw()
        self.display.present()
