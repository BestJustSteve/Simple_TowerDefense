"""Coordinate gameplay, economy, combat and rendering."""

import json
from time import perf_counter

import pygame

from simple_tower_defense import settings
from simple_tower_defense.core import (
    campaign,
    challenges,
    custom_maps,
    custom_waves,
    difficulty,
    endless,
    persistence,
    statistics,
    support,
)
from simple_tower_defense.core.game_map import GameMap
from simple_tower_defense.core.performance import FrameMetrics
from simple_tower_defense.core.tower_config import load_tower_configs
from simple_tower_defense.systems.combat import CombatMixin
from simple_tower_defense.systems.placement import TowerPlacement
from simple_tower_defense.systems.spawner import EnemySpawner
from simple_tower_defense.systems.support_actions import SupportActionsMixin
from simple_tower_defense.systems.tower_actions import TowerActionsMixin
from simple_tower_defense.ui.audio import Audio
from simple_tower_defense.ui.battlefield_renderer import BattlefieldRendererMixin
from simple_tower_defense.ui.display import Display
from simple_tower_defense.ui.editor import Editor
from simple_tower_defense.ui.effects import Effects
from simple_tower_defense.ui.environment import Environment
from simple_tower_defense.ui.menu import Menu, Screen
from simple_tower_defense.ui.statistics_screen import StatisticsScreen
from simple_tower_defense.ui.terrain_cache import TerrainCache


class Game(CombatMixin, TowerActionsMixin, SupportActionsMixin, BattlefieldRendererMixin):
    def __init__(self):
        pygame.init()
        self.audio = Audio()
        self.display = Display()
        self.screen = self.display.canvas
        pygame.display.set_caption(settings.TITLE)
        self.clock = pygame.time.Clock()
        self.performance = FrameMetrics()
        self.performance_enabled = False
        self.terrain_cache = TerrainCache()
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
        preferences = self.store.read("preferences")
        persistence.load_preferences(self, preferences)
        self.display.restore(preferences)

    def reset_level(self, map_path, mode="Normal", game_mode="Classic", modifiers=()):
        if game_mode not in endless.MODES:
            raise ValueError("Invalid game mode.")
        self.modifiers = challenges.validate(modifiers, map_path.name, game_mode)
        self.game_mode = game_mode
        records = self.store.read("records") if hasattr(self, "store") else None
        self.campaign_towers = campaign.unlocked_towers(records)
        self.difficulty = mode
        self.current_map = map_path
        self.speed = 1
        self.game_over = self.victory = False
        self.screen_state = Screen.PLAYING
        self.game_map = GameMap(map_path)
        self.environment = Environment(self.game_map)
        self.gold, self.lives = challenges.resources(self.game_map, mode, self.modifiers)
        self.wave = 1
        self.kills = 0
        self.run_statistics = statistics.new_run()
        self.support = support.SupportState()
        self.enemies = []
        self.projectiles = []
        self.effects = Effects()
        self.tower_configs = load_tower_configs(settings.TOWERS_CONFIG)
        self.enemy_types = json.loads(settings.ENEMIES_CONFIG.read_text(encoding="utf-8"))
        self.enemy_types = difficulty.scale_enemies(self.enemy_types, mode)
        self.enemy_types = challenges.scale_enemies(self.enemy_types, self.modifiers)
        self.waves = custom_waves.for_map(
            map_path,
            difficulty.wave_path(map_path),
            self.enemy_types,
            game_mode,
        )
        interval = difficulty.PROFILES[mode][4] * challenges.interval_scale(self.modifiers)
        self.waves = [type(w)(w.interval * interval, w.enemies) for w in self.waves]
        self.placement = TowerPlacement(self.game_map)
        self.selected_config = self.selected_tower = None
        self.spawner = EnemySpawner(self.game_map.get_waypoints())
        self.spawner.set_routes(self.game_map.get_routes())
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
        self.save_message = (
            "Checkpoint saved." if ok else ("Could not save checkpoint: " + self.store.last_error)
        )
        return ok

    def continue_game(self):
        data = self.store.read("checkpoint")
        if data and persistence.restore(self, data):
            self.save_message = "Checkpoint restored."
            return True
        self.save_message = "No valid checkpoint available."
        if self.store.last_error:
            self.save_message = "Checkpoint unavailable: " + self.store.last_error
        return False

    def new_run(self, path, mode="Normal", game_mode="Classic", modifiers=()):
        if game_mode == "Campaign" and path.name not in campaign.unlocked_stages(
            self.store.read("records")
        ):
            self.save_message = "Complete the previous campaign stage first."
            return False
        self.reset_level(path, mode, game_mode, modifiers)
        self.save_checkpoint()

    def save_preferences(self):
        data = persistence.preferences(self)
        data["display"] = self.display.preferences()
        return self.store.write("preferences", data)

    def level_label(self, path, name):
        records = self.store.read("records") or {}
        levels = records.get("levels", {})
        record = levels.get(path.name, {}) if isinstance(levels, dict) else {}
        if isinstance(record, dict) and record.get("victory") is True:
            return f"{name} (Completed)"
        return name

    def handle_left_click(self, position):
        if self.support_click(position):
            return
        for rect, branch in self.specialization_buttons():
            if rect.collidepoint(position):
                self.specialize_selected(branch)
                return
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
            if self.display.handle_event(event):
                if event.type == pygame.KEYDOWN:
                    self.save_preferences()
                continue
            event = self.display.map_event(event)
            if event is None:
                continue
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
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_b:
                self.toggle_support()
                return
            for key, power in support.POWERS.items():
                if event.key == pygame.key.key_code(power.key.lower()):
                    self.support.panel_open = True
                    self.clear_selection()
                    if key != "meteor":
                        self.support.aiming = False
                    self.use_support(key)
                    return
            if pygame.K_1 <= event.key <= pygame.K_7:
                self.support.panel_open = self.support.aiming = False
        if event.type == pygame.KEYDOWN and event.key == pygame.K_F3:
            self.performance_enabled = not self.performance_enabled
            self.performance.clear()
            return
        if event.type == pygame.KEYDOWN and event.key in (pygame.K_y, pygame.K_h):
            self.specialize_selected("power" if event.key == pygame.K_y else "utility")
            return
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
                if self.support.aiming:
                    self.support.message = "Target cancelled."
                self.support.aiming = False
                self.clear_selection()

    def update(self, delta_time):
        if self.screen_state == Screen.PLAYING and not (self.game_over or self.victory):
            self.effects.update(delta_time)
            self.update_enemies(delta_time)
            self.update_towers(delta_time)
            self.update_projectiles(delta_time)
            self.resolve_enemies()
            self.support.advance(delta_time, self.wave_active)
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

    def run(self):
        self.screen_state = Screen.MAIN
        try:
            while self.running:
                dt = self.clock.tick(settings.FPS) / 1000
                self.handle_events()
                self.audio.sync(self.screen_state.name, self.victory)
                measuring = self.performance_enabled and self.screen_state == Screen.PLAYING
                if measuring:
                    update_start = perf_counter()
                if self.screen_state == Screen.PLAYING:
                    if not (self.game_over or self.victory):
                        self.environment.advance(dt)
                    for _ in range(self.speed):
                        self.update(min(dt, 0.05))
                if measuring:
                    render_start = perf_counter()
                    self.render()
                    self.performance.record(
                        (render_start - update_start) * 1000,
                        (perf_counter() - render_start) * 1000,
                    )
                else:
                    self.render()
        finally:
            self.save_preferences()
            pygame.quit()
