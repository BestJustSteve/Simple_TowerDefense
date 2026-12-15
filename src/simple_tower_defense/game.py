"""Main game engine."""

import pygame

from simple_tower_defense import settings
from simple_tower_defense.core.game_map import GameMap
from simple_tower_defense.core.tower_config import (
    TowerConfig,
    load_tower_configs,
)
from simple_tower_defense.entities.enemy import Enemy
from simple_tower_defense.entities.projectile import Projectile
from simple_tower_defense.entities.tower import Tower
from simple_tower_defense.systems.placement import TowerPlacement
from simple_tower_defense.systems.spawner import EnemySpawner


class Game:
    """Manages the game lifecycle and main game loop."""

    def __init__(self) -> None:
        pygame.init()

        self.screen = pygame.display.set_mode((settings.SCREEN_WIDTH, settings.SCREEN_HEIGHT))

        pygame.display.set_caption(settings.TITLE)

        self.clock = pygame.time.Clock()
        self.font = pygame.font.Font(None, 28)
        self.small_font = pygame.font.Font(None, 23)

        self.running = True
        self.game_over = False

        # Map
        self.game_map = GameMap(settings.DEFAULT_MAP)

        # Player state
        self.gold = self.game_map.starting_gold
        self.lives = self.game_map.starting_lives
        self.wave = 1

        # Entities
        self.enemies: list[Enemy] = []
        self.projectiles: list[Projectile] = []

        # Tower management
        self.tower_configs = load_tower_configs(settings.TOWERS_CONFIG)

        self.placement = TowerPlacement(self.game_map)

        self.selected_config: TowerConfig | None = None
        self.selected_tower: Tower | None = None

        # Wave management
        self.spawner = EnemySpawner(self.game_map.get_waypoints())

        self.wave_active = False

        # User interface
        self.tower_buttons: dict[str, pygame.Rect] = {}

        for index, tower_id in enumerate(self.tower_configs):
            self.tower_buttons[tower_id] = pygame.Rect(
                settings.MAP_WIDTH + 20,
                settings.HUD_HEIGHT + 60 + index * 85,
                settings.SIDEBAR_WIDTH - 40,
                75,
            )

        self.start_wave_button = pygame.Rect(
            settings.MAP_WIDTH + 20,
            settings.SCREEN_HEIGHT - 70,
            settings.SIDEBAR_WIDTH - 40,
            45,
        )

    def start_wave(self) -> None:
        """Begin the next enemy wave."""

        if self.wave_active or self.game_over:
            return

        self.spawner.start(5 + (self.wave - 1) * 2)
        self.wave_active = True

    def clear_selection(self) -> None:
        """Clear tower and placement selections."""

        self.selected_config = None
        self.selected_tower = None

    def select_tower_type(self, tower_id: str) -> None:
        """Select a tower type for placement."""

        self.selected_tower = None
        self.selected_config = self.tower_configs[tower_id]

    def purchase_tower(
        self,
        grid_position: tuple[int, int],
    ) -> bool:
        """Purchase and place the currently selected tower."""

        if self.selected_config is None or self.game_over:
            return False

        tower = self.placement.place(
            grid_position,
            self.selected_config,
            self.gold,
        )

        if tower is None:
            return False

        self.gold -= tower.config.cost

        return True

    def handle_left_click(
        self,
        position: tuple[int, int],
    ) -> None:
        """Handle tower selection and placement."""

        if self.game_over:
            return

        if self.start_wave_button.collidepoint(position):
            self.start_wave()
            return

        for tower_id, button in self.tower_buttons.items():
            if button.collidepoint(position):
                self.select_tower_type(tower_id)
                return

        grid_position = self.game_map.pixel_to_grid(position)

        if self.selected_config is not None:
            self.purchase_tower(grid_position)
            return

        self.selected_tower = self.placement.get_tower(grid_position)

    def handle_events(self) -> None:
        """Process user input and application events."""

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False

            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    self.running = False

                elif event.key == pygame.K_SPACE:
                    self.start_wave()

                elif event.key == pygame.K_1:
                    if not self.game_over:
                        self.select_tower_type("arrow")

                elif event.key == pygame.K_c:
                    self.clear_selection()

            elif event.type == pygame.MOUSEBUTTONDOWN:
                if event.button == 1:
                    self.handle_left_click(event.pos)

                elif event.button == 3:
                    self.clear_selection()

    def update_enemies(self, delta_time: float) -> None:
        """Spawn and move enemies."""

        self.enemies.extend(self.spawner.update(delta_time))

        for enemy in self.enemies:
            enemy.update(delta_time)

    def update_towers(self, delta_time: float) -> None:
        """Update towers and create projectiles."""

        for tower in self.placement.towers.values():
            projectile = tower.update(
                delta_time,
                self.enemies,
            )

            if projectile is not None:
                self.projectiles.append(projectile)

    def update_projectiles(self, delta_time: float) -> None:
        """Update and remove inactive projectiles."""

        for projectile in self.projectiles:
            projectile.update(delta_time)

        self.projectiles = [projectile for projectile in self.projectiles if projectile.active]

    def resolve_enemies(self) -> None:
        """Process enemy deaths, rewards, and escaped enemies."""

        remaining_enemies: list[Enemy] = []

        for enemy in self.enemies:
            if not enemy.is_alive:
                self.gold += enemy.reward

            elif enemy.reached_exit:
                self.lives = max(0, self.lives - 1)

            else:
                remaining_enemies.append(enemy)

        self.enemies = remaining_enemies

    def update_wave(self) -> None:
        """Check game-over and wave completion conditions."""

        if self.lives <= 0:
            self.game_over = True
            self.wave_active = False
            self.clear_selection()
            return

        if self.wave_active and not self.spawner.is_active and not self.enemies:
            self.wave_active = False
            self.wave += 1

    def update(self, delta_time: float) -> None:
        """Update the complete game state."""

        if self.game_over:
            return

        self.update_enemies(delta_time)
        self.update_towers(delta_time)
        self.update_projectiles(delta_time)
        self.resolve_enemies()
        self.update_wave()

    def draw_text(
        self,
        text: str,
        position: tuple[int, int],
        color: tuple[int, int, int] = settings.TEXT_COLOR,
        small: bool = False,
    ) -> None:
        """Render text at a screen position."""

        font = self.small_font if small else self.font

        surface = font.render(text, True, color)

        self.screen.blit(surface, position)

    def draw_hud(self) -> None:
        """Render the heads-up display."""

        pygame.draw.rect(
            self.screen,
            settings.HUD_COLOR,
            (0, 0, settings.SCREEN_WIDTH, settings.HUD_HEIGHT),
        )

        labels = [
            (f"Gold: {self.gold}", 25, settings.GOLD_COLOR),
            (f"Lives: {self.lives}", 200, settings.TEXT_COLOR),
            (f"Wave: {self.wave}", 375, settings.TEXT_COLOR),
            (
                f"FPS: {self.clock.get_fps():.0f}",
                550,
                settings.TEXT_COLOR,
            ),
            (
                f"Towers: {len(self.placement.towers)}",
                725,
                settings.TEXT_COLOR,
            ),
        ]

        for text, x, color in labels:
            self.draw_text(text, (x, 30), color)

    def draw_tower_buttons(self) -> None:
        """Render available tower purchase options."""

        for tower_id, button in self.tower_buttons.items():
            config = self.tower_configs[tower_id]
            affordable = self.gold >= config.cost

            color = settings.BUTTON_COLOR

            if not affordable:
                color = settings.BUTTON_DISABLED_COLOR

            elif self.selected_config == config:
                color = settings.BUTTON_SELECTED_COLOR

            pygame.draw.rect(
                self.screen,
                color,
                button,
                border_radius=5,
            )

            pygame.draw.rect(
                self.screen,
                settings.BUTTON_BORDER_COLOR,
                button,
                width=1,
                border_radius=5,
            )

            self.draw_text(
                config.name,
                (button.x + 10, button.y + 10),
            )

            self.draw_text(
                f"Cost: {config.cost} Gold",
                (button.x + 10, button.y + 42),
                settings.GOLD_COLOR,
                small=True,
            )

    def draw_tower_details(self) -> None:
        """Render the selected tower's statistics."""

        config = self.selected_config

        if self.selected_tower is not None:
            config = self.selected_tower.config

        if config is None:
            config = self.tower_configs["arrow"]

        labels = [
            config.name,
            f"Damage: {config.damage}",
            f"Range: {config.range:g} px",
            f"Cooldown: {config.cooldown:g}s",
            f"Projectile: {config.projectile_speed:g} px/s",
        ]

        x = settings.MAP_WIDTH + 20
        y = settings.HUD_HEIGHT + 160

        for index, label in enumerate(labels):
            self.draw_text(
                label,
                (x, y + index * 25),
                small=True,
            )

    def draw_sidebar(self) -> None:
        """Render tower controls and wave information."""

        pygame.draw.rect(
            self.screen,
            settings.SIDEBAR_COLOR,
            (
                settings.MAP_WIDTH,
                settings.HUD_HEIGHT,
                settings.SIDEBAR_WIDTH,
                settings.MAP_HEIGHT,
            ),
        )

        x = settings.MAP_WIDTH + 20

        self.draw_text(
            "Build Towers",
            (x, settings.HUD_HEIGHT + 20),
        )

        self.draw_tower_buttons()
        self.draw_tower_details()

        labels = [
            f"Enemies: {len(self.enemies)}",
            f"Pending: {self.spawner.remaining_enemies}",
            f"Projectiles: {len(self.projectiles)}",
            "",
            "1: Select Arrow Tower",
            "Left Click: Build/Select",
            "Right Click/C: Cancel",
            "Space: Start Wave",
        ]

        for index, label in enumerate(labels):
            self.draw_text(
                label,
                (x, settings.HUD_HEIGHT + 310 + index * 25),
                small=True,
            )

        color = settings.BUTTON_COLOR
        label = "Start Wave"

        if self.game_over:
            color = settings.EXIT_COLOR
            label = "Game Over"

        elif self.wave_active:
            color = settings.BUTTON_DISABLED_COLOR
            label = "Wave Active"

        pygame.draw.rect(
            self.screen,
            color,
            self.start_wave_button,
            border_radius=5,
        )

        text = self.font.render(
            label,
            True,
            settings.TEXT_COLOR,
        )

        self.screen.blit(
            text,
            text.get_rect(center=self.start_wave_button.center),
        )

    def draw_placement_preview(self) -> None:
        """Render a tower preview beneath the mouse."""

        if self.selected_config is None:
            return

        mouse_position = pygame.mouse.get_pos()

        grid_position = self.game_map.pixel_to_grid(mouse_position)

        column, row = grid_position

        if not (0 <= column < self.game_map.columns and 0 <= row < self.game_map.rows):
            return

        valid = self.placement.can_place(
            grid_position,
            self.selected_config,
            self.gold,
        )

        color = settings.VALID_PLACEMENT_COLOR if valid else settings.INVALID_PLACEMENT_COLOR

        tile_size = self.game_map.tile_size

        rect = pygame.Rect(
            column * tile_size,
            settings.HUD_HEIGHT + row * tile_size,
            tile_size,
            tile_size,
        )

        overlay = pygame.Surface(
            (tile_size, tile_size),
            pygame.SRCALPHA,
        )

        overlay.fill((*color, 100))
        self.screen.blit(overlay, rect)

        pygame.draw.rect(
            self.screen,
            color,
            rect,
            width=2,
        )

        if valid:
            preview = Tower(
                grid_position=grid_position,
                position=self.game_map.grid_to_pixel(grid_position),
                config=self.selected_config,
            )

            preview.draw_range(self.screen)
            preview.draw(self.screen)

    def draw_game_over(self) -> None:
        """Render the game-over message."""

        overlay = pygame.Surface(
            (settings.SCREEN_WIDTH, settings.SCREEN_HEIGHT),
            pygame.SRCALPHA,
        )

        overlay.fill((0, 0, 0, 180))
        self.screen.blit(overlay, (0, 0))

        font = pygame.font.Font(None, 72)

        title = font.render(
            "GAME OVER",
            True,
            settings.ENEMY_COLOR,
        )

        self.screen.blit(
            title,
            title.get_rect(center=self.screen.get_rect().center),
        )

    def render(self) -> None:
        """Render the current game state."""

        self.screen.fill(settings.BACKGROUND_COLOR)

        self.game_map.draw(self.screen)

        # Restrict battlefield graphics to the map.
        map_rect = pygame.Rect(
            0,
            settings.HUD_HEIGHT,
            settings.MAP_WIDTH,
            settings.MAP_HEIGHT,
        )

        self.screen.set_clip(map_rect)

        if self.selected_tower is not None:
            self.selected_tower.draw_range(self.screen)

        for tower in self.placement.towers.values():
            tower.draw(self.screen)

        for enemy in self.enemies:
            enemy.draw(self.screen)

        for projectile in self.projectiles:
            projectile.draw(self.screen)

        if not self.game_over:
            self.draw_placement_preview()

        self.screen.set_clip(None)

        self.draw_hud()
        self.draw_sidebar()

        if self.game_over:
            self.draw_game_over()

        pygame.display.flip()

    def run(self) -> None:
        """Execute the main game loop."""

        try:
            while self.running:
                delta_time = self.clock.tick(settings.FPS) / 1000.0

                self.handle_events()
                self.update(delta_time)
                self.render()

        finally:
            pygame.quit()
