"""Main game engine."""

import pygame

from simple_tower_defense import settings
from simple_tower_defense.core.game_map import GameMap
from simple_tower_defense.entities.enemy import Enemy
from simple_tower_defense.systems.spawner import EnemySpawner


class Game:
    """Manages the game lifecycle and main game loop."""

    def __init__(self) -> None:
        pygame.init()

        self.screen = pygame.display.set_mode((settings.SCREEN_WIDTH, settings.SCREEN_HEIGHT))

        pygame.display.set_caption(settings.TITLE)

        self.clock = pygame.time.Clock()
        self.font = pygame.font.Font(None, 28)
        self.running = True
        self.game_over = False

        self.game_map = GameMap(settings.DEFAULT_MAP)

        self.gold = self.game_map.starting_gold
        self.lives = self.game_map.starting_lives
        self.wave = 1

        self.enemies: list[Enemy] = []

        self.spawner = EnemySpawner(self.game_map.get_waypoints())

        self.wave_active = False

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

            elif event.type == pygame.MOUSEBUTTONDOWN:
                if event.button == 1 and self.start_wave_button.collidepoint(event.pos):
                    self.start_wave()

    def update(self, delta_time: float) -> None:
        """Update the game state."""

        if self.game_over:
            return

        self.enemies.extend(self.spawner.update(delta_time))

        for enemy in self.enemies:
            enemy.update(delta_time)

        remaining_enemies: list[Enemy] = []

        for enemy in self.enemies:
            if not enemy.is_alive:
                self.gold += enemy.reward

            elif enemy.reached_exit:
                self.lives = max(0, self.lives - 1)

            else:
                remaining_enemies.append(enemy)

        self.enemies = remaining_enemies

        if self.lives <= 0:
            self.game_over = True
            self.wave_active = False
            return

        if self.wave_active and not self.spawner.is_active and not self.enemies:
            self.wave_active = False
            self.wave += 1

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
            (f"FPS: {self.clock.get_fps():.0f}", 550, settings.TEXT_COLOR),
        ]

        for text, x, color in labels:
            surface = self.font.render(text, True, color)
            self.screen.blit(surface, (x, 30))

    def draw_sidebar(self) -> None:
        """Render the tower selection panel."""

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

        labels = [
            "Build Towers",
            f"Enemies: {len(self.enemies)}",
            f"Pending: {self.spawner.remaining_enemies}",
        ]

        for index, label in enumerate(labels):
            surface = self.font.render(
                label,
                True,
                settings.TEXT_COLOR,
            )

            self.screen.blit(
                surface,
                (
                    settings.MAP_WIDTH + 20,
                    settings.HUD_HEIGHT + 20 + index * 40,
                ),
            )

        button_color = (65, 105, 75)
        button_label = "Start Wave"

        if self.game_over:
            button_color = (100, 45, 45)
            button_label = "Game Over"

        elif self.wave_active:
            button_color = (75, 75, 75)
            button_label = "Wave Active"

        pygame.draw.rect(
            self.screen,
            button_color,
            self.start_wave_button,
            border_radius=5,
        )

        button_text = self.font.render(
            button_label,
            True,
            settings.TEXT_COLOR,
        )

        self.screen.blit(
            button_text,
            button_text.get_rect(center=self.start_wave_button.center),
        )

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

        for enemy in self.enemies:
            enemy.draw(self.screen)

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
