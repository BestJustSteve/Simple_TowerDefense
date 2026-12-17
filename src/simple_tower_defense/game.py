"""Coordinate gameplay, economy, combat and rendering."""

import json

import pygame

from simple_tower_defense import settings
from simple_tower_defense.core import (
    campaign,
    custom_maps,
    difficulty,
    endless,
    persistence,
    statistics,
)
from simple_tower_defense.core.game_map import GameMap
from simple_tower_defense.core.tower_config import load_tower_configs
from simple_tower_defense.core.wave_config import load_waves
from simple_tower_defense.entities.tower import Tower
from simple_tower_defense.systems.placement import TowerPlacement
from simple_tower_defense.systems.spawner import EnemySpawner
from simple_tower_defense.ui.audio import Audio
from simple_tower_defense.ui.editor import Editor
from simple_tower_defense.ui.effects import Effects
from simple_tower_defense.ui.menu import Menu, Screen
from simple_tower_defense.ui.sprites import draw_terrain
from simple_tower_defense.ui.statistics_screen import StatisticsScreen


class Game:
    def __init__(self):
        pygame.init()
        self.audio = Audio()
        self.screen = pygame.display.set_mode((settings.SCREEN_WIDTH, settings.SCREEN_HEIGHT))
        pygame.display.set_caption(settings.TITLE)
        self.clock = pygame.time.Clock()
        self.font = pygame.font.Font(None, 28)
        self.small_font = pygame.font.Font(None, 21)
        self.running = True
        self.menu = Menu(self)
        self.speed = 1
        self.show_fps = True
        self.screen_state = Screen.PLAYING
        self.reset_level(settings.DEFAULT_MAP)
        self.store = persistence.Store()
        self.editor = Editor(self)
        self.statistics_screen = StatisticsScreen(self)
        self.save_message = ""
        persistence.load_preferences(self, self.store.read("preferences"))

    def reset_level(self, map_path, mode="Normal", game_mode="Classic"):
        if game_mode not in endless.MODES:
            raise ValueError("Invalid game mode.")
        self.game_mode = game_mode
        records = self.store.read("records") if hasattr(self, "store") else None
        self.campaign_towers = campaign.unlocked_towers(records)
        self.difficulty = mode
        self.current_map = map_path
        self.speed = 1
        self.game_over = self.victory = False
        self.screen_state = Screen.PLAYING
        self.game_map = GameMap(map_path)
        self.gold, self.lives = difficulty.resources(self.game_map, mode)
        self.wave = 1
        self.kills = 0
        self.run_statistics = statistics.new_run()
        self.enemies = []
        self.projectiles = []
        self.effects = Effects()
        self.tower_configs = load_tower_configs(settings.TOWERS_CONFIG)
        self.enemy_types = json.loads(settings.ENEMIES_CONFIG.read_text(encoding="utf-8"))
        self.enemy_types = difficulty.scale_enemies(self.enemy_types, mode)
        self.waves = load_waves(difficulty.wave_path(map_path), self.enemy_types)
        interval = difficulty.PROFILES[mode][4]
        self.waves = [type(w)(w.interval * interval, w.enemies) for w in self.waves]
        self.placement = TowerPlacement(self.game_map)
        self.selected_config = self.selected_tower = None
        self.spawner = EnemySpawner(self.game_map.get_waypoints())
        self.wave_active = False
        x = settings.MAP_WIDTH + 12
        self.tower_buttons = {
            key: pygame.Rect(x, 116 + i * 37, 216, 33) for i, key in enumerate(self.tower_configs)
        }
        self.upgrade_button = pygame.Rect(x, 493, 216, 32)
        self.sell_button = pygame.Rect(x, 531, 216, 32)
        self.start_wave_button = pygame.Rect(x, 663, 216, 43)

    def save_checkpoint(self):
        try:
            data = persistence.capture(self)
        except ValueError:
            self.save_message = "Save available between waves only."
            return False
        ok = self.store.write("checkpoint", data)
        self.save_message = "Checkpoint saved." if ok else "Could not save checkpoint."
        return ok

    def continue_game(self):
        data = self.store.read("checkpoint")
        if data and persistence.restore(self, data):
            self.save_message = "Checkpoint restored."
            return True
        self.save_message = "No valid checkpoint available."
        return False

    def new_run(self, path, mode="Normal", game_mode="Classic"):
        if game_mode == "Campaign" and path.name not in campaign.unlocked_stages(
            self.store.read("records")
        ):
            self.save_message = "Complete the previous campaign stage first."
            return False
        self.reset_level(path, mode, game_mode)
        self.save_checkpoint()

    def save_preferences(self):
        return self.store.write("preferences", persistence.preferences(self))

    def level_label(self, path, name):
        records = self.store.read("records") or {}
        levels = records.get("levels", {})
        record = levels.get(path.name, {}) if isinstance(levels, dict) else {}
        if isinstance(record, dict) and record.get("victory") is True:
            return f"{name} (Completed)"
        return name

    def start_wave(self):
        if not (self.wave_active or self.game_over or self.victory):
            if self.game_mode == "Endless":
                wave = endless.generate_wave(self.wave, difficulty.PROFILES[self.difficulty][4])
                enemies = endless.scale_health(self.enemy_types, self.wave)
            else:
                wave = self.waves[self.wave - 1]
                enemies = self.enemy_types
            self.spawner.start_wave(wave, enemies)
            self.wave_active = True
            self.audio.play("wave")

    def clear_selection(self):
        self.selected_config = self.selected_tower = None

    def tower_available(self, tower_id):
        return self.game_mode != "Campaign" or tower_id in self.campaign_towers

    def select_tower_type(self, tower_id):
        if not self.tower_available(tower_id):
            self.clear_selection()
            return
        self.selected_tower = None
        self.selected_config = self.tower_configs[tower_id]

    def purchase_tower(self, grid_position):
        if self.selected_config is not None and not self.tower_available(self.selected_config.id):
            return False
        if self.selected_config is None or self.game_over or self.victory:
            return False
        tower = self.placement.place(grid_position, self.selected_config, self.gold)
        if tower is None:
            return False
        self.gold -= tower.config.cost
        statistics.add(self.run_statistics, "built", tower=tower.config.id)
        statistics.add(self.run_statistics, "spent", tower.config.cost)
        self.audio.play("purchase")
        return True

    def upgrade_selected(self):
        if self.selected_tower is not None and not (self.game_over or self.victory):
            before_gold = self.gold
            self.gold -= self.selected_tower.upgrade(self.gold)
            if self.gold < before_gold:
                self.audio.play("upgrade")
                statistics.add(self.run_statistics, "upgraded", tower=self.selected_tower.config.id)
                statistics.add(self.run_statistics, "spent", before_gold - self.gold)

    def sell_selected(self):
        if self.selected_tower is not None and not (self.game_over or self.victory):
            tower = self.selected_tower
            self.gold += tower.sell_value
            statistics.add(self.run_statistics, "sold", tower=tower.config.id)
            statistics.add(self.run_statistics, "earned", tower.sell_value)
            self.audio.play("sell")
            del self.placement.towers[tower.grid_position]
            self.clear_selection()

    def handle_left_click(self, position):
        if self.game_over or self.victory:
            return
        for button, action in (
            (self.start_wave_button, self.start_wave),
            (self.upgrade_button, self.upgrade_selected),
            (self.sell_button, self.sell_selected),
        ):
            if button.collidepoint(position):
                action()
                return
        for key, button in self.tower_buttons.items():
            if button.collidepoint(position):
                self.select_tower_type(key)
                return
        grid = self.game_map.pixel_to_grid(position)
        if self.selected_config is not None:
            self.purchase_tower(grid)
        else:
            self.selected_tower = self.placement.get_tower(grid)

    def handle_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
            elif self.screen_state == Screen.STATISTICS:
                self.statistics_screen.handle(event)
            elif self.screen_state == Screen.EDITOR:
                self.editor.handle(event)
            elif self.screen_state != Screen.PLAYING:
                self.menu.handle(event)
            elif event.type == pygame.KEYDOWN and event.key in (pygame.K_ESCAPE, pygame.K_p):
                self.screen_state = Screen.PAUSED
            elif event.type == pygame.KEYDOWN and event.key == pygame.K_f:
                self.cycle_speed()
            elif (
                event.type == pygame.MOUSEBUTTONDOWN
                and event.button == 1
                and self.menu.pause_button.collidepoint(event.pos)
            ):
                self.screen_state = Screen.PAUSED
            elif (
                event.type == pygame.MOUSEBUTTONDOWN
                and event.button == 1
                and self.menu.speed_button.collidepoint(event.pos)
            ):
                self.cycle_speed()
            else:
                self.handle_game_event(event)

    def cycle_speed(self):
        self.speed = {1: 2, 2: 3, 3: 1}[self.speed]

    def handle_game_event(self, event):
        if event.type == pygame.QUIT:
            self.running = False
        elif event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                self.running = False
            elif event.key == pygame.K_SPACE:
                self.start_wave()
            elif event.key == pygame.K_c:
                self.clear_selection()
            elif event.key == pygame.K_u:
                self.upgrade_selected()
            elif event.key == pygame.K_s:
                self.sell_selected()
            elif event.key == pygame.K_t and self.selected_tower is not None:
                self.selected_tower.cycle_targeting()
            elif pygame.K_1 <= event.key <= pygame.K_7 and not (self.game_over or self.victory):
                keys = list(self.tower_configs)
                index = event.key - pygame.K_1
                if index < len(keys):
                    self.select_tower_type(keys[index])
        elif event.type == pygame.MOUSEBUTTONDOWN:
            if event.button == 1:
                self.handle_left_click(event.pos)
            elif event.button == 3:
                self.clear_selection()

    def update_enemies(self, delta_time):
        self.enemies.extend(self.spawner.update(delta_time))
        for enemy in self.enemies:
            before = enemy.position.copy()
            enemy.update(delta_time)
            enemy.walk_distance = getattr(enemy, "walk_distance", 0.0) + before.distance_to(
                enemy.position
            )
        for enemy in self.enemies:
            enemy.heal_allies(self.enemies, max(0.0, delta_time))

    def update_towers(self, delta_time):
        for tower in self.placement.towers.values():
            tower.recoil = max(0.0, getattr(tower, "recoil", 0.0) - delta_time)
            projectile = tower.update(delta_time, self.enemies)
            if projectile is not None:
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
                self.gold += enemy.reward
                self.kills += 1
                statistics.add(self.run_statistics, "kills")
                statistics.add(self.run_statistics, "earned", enemy.reward)
                self.audio.play("enemy_down")
                self.effects.add("burst", enemy.position, enemy.color, 0.5, 30)
                self.effects.add(
                    "text", enemy.position, settings.GOLD_COLOR, 0.9, text=f"+{enemy.reward}g"
                )
            elif enemy.reached_exit:
                self.lives = max(0, self.lives - 1)
            else:
                remaining.append(enemy)
        self.enemies = remaining

    def update_wave(self):
        if self.lives <= 0:
            self.game_over = True
            self.wave_active = False
            self.clear_selection()
        elif self.wave_active and not self.spawner.is_active and not self.enemies:
            self.wave_active = False
            self.gold += difficulty.PROFILES[self.difficulty][5]
            statistics.add(self.run_statistics, "waves")
            statistics.add(self.run_statistics, "earned", difficulty.PROFILES[self.difficulty][5])
            if self.game_mode != "Endless" and self.wave == len(self.waves):
                self.victory = True
                self.clear_selection()
            elif self.wave >= endless.MAX_WAVE:
                self.game_over = True
                self.clear_selection()
            else:
                self.wave += 1
                self.save_checkpoint()

    def update(self, delta_time):
        if self.screen_state == Screen.PLAYING and not (self.game_over or self.victory):
            self.effects.update(delta_time)
            self.update_enemies(delta_time)
            self.update_towers(delta_time)
            self.update_projectiles(delta_time)
            self.resolve_enemies()
            self.update_wave()
            if self.game_over or self.victory:
                self.screen_state = Screen.RESULT
                if persistence.record_result(self.store, self):
                    self.save_message = "Result recorded."
                else:
                    self.save_message = "Could not record result."
                stats_ok = self.finish_statistics()
                if stats_ok and not self.store.clear("checkpoint"):
                    self.save_message = "Could not remove old checkpoint."

    def finish_statistics(self):
        try:
            maps = custom_maps.library(self.store.directory / "custom_maps")
            earned = statistics.finish(
                self.store,
                self.run_statistics,
                self.victory,
                self.current_map.name.startswith("custom_"),
                len(maps),
            )
        except (OSError, ValueError) as error:
            self.save_message = str(error)
            return False
        if earned:
            self.save_message = "Unlocked: " + statistics.titles(earned)
        return True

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

    def draw_button(self, rect, label, enabled=True, selected=False):
        color = settings.BUTTON_SELECTED_COLOR if selected else settings.BUTTON_COLOR
        if not enabled:
            color = settings.BUTTON_DISABLED_COLOR
        pygame.draw.rect(self.screen, color, rect, border_radius=5)
        text = self.small_font.render(label, True, settings.TEXT_COLOR)
        self.screen.blit(text, text.get_rect(center=rect.center))

    def draw_sidebar(self):
        x = settings.MAP_WIDTH + 12
        pygame.draw.rect(
            self.screen,
            settings.SIDEBAR_COLOR,
            (settings.MAP_WIDTH, 80, settings.SIDEBAR_WIDTH, settings.MAP_HEIGHT),
        )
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
        cost = tower.upgrade_cost if tower else None
        upgrade = f"Upgrade (U): {cost} gold" if cost else "Upgrade (U)"
        if tower and cost is None:
            upgrade = "Maximum level"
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
        self.draw_text(f"{self.difficulty} | {self.game_mode}", (x, 629), small=True)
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

    def draw_placement_preview(self):
        if self.selected_config is None:
            return
        grid = self.game_map.pixel_to_grid(pygame.mouse.get_pos())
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
            pygame.display.flip()
            return
        if self.screen_state == Screen.EDITOR:
            self.editor.draw()
            pygame.display.flip()
            return
        self.screen.fill(settings.BACKGROUND_COLOR)
        draw_terrain(self.screen, self.game_map)
        self.screen.set_clip(pygame.Rect(0, 80, settings.MAP_WIDTH, settings.MAP_HEIGHT))
        if self.selected_tower:
            self.selected_tower.draw_range(self.screen)
        for entity in [*self.placement.towers.values(), *self.enemies, *self.projectiles]:
            entity.draw(self.screen)
        self.effects.draw(self.screen, self.small_font)
        if self.screen_state == Screen.PLAYING and not (self.game_over or self.victory):
            self.draw_placement_preview()
        self.screen.set_clip(None)
        self.draw_hud()
        self.draw_sidebar()
        self.menu.draw()
        pygame.display.flip()

    def run(self):
        self.screen_state = Screen.MAIN
        try:
            while self.running:
                dt = self.clock.tick(settings.FPS) / 1000
                self.handle_events()
                self.audio.sync(self.screen_state.name, self.victory)
                if self.screen_state == Screen.PLAYING:
                    for _ in range(self.speed):
                        self.update(min(dt, 0.05))
                self.render()
        finally:
            self.save_preferences()
            pygame.quit()
