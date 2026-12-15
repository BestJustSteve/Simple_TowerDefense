"""Main game engine."""

import pygame

from simple_tower_defense import settings


class Game:
    """Manages the game lifecycle and main game loop."""

    def __init__(self) -> None:
        pygame.init()

        self.screen = pygame.display.set_mode((settings.SCREEN_WIDTH, settings.SCREEN_HEIGHT))

        pygame.display.set_caption(settings.TITLE)

        self.clock = pygame.time.Clock()
        self.font = pygame.font.Font(None, 28)
        self.running = True

        self.gold = settings.STARTING_GOLD
        self.lives = settings.STARTING_LIVES
        self.wave = 1

    def handle_events(self) -> None:
        """Process user input and application events."""

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False

            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    self.running = False

    def update(self, delta_time: float) -> None:
        """Update the game state."""

        # Future enemy, tower, and projectile updates.

    def draw_map(self) -> None:
        """Render the game map and tile grid."""

        map_rect = pygame.Rect(
            0,
            settings.HUD_HEIGHT,
            settings.MAP_WIDTH,
            settings.MAP_HEIGHT,
        )

        pygame.draw.rect(
            self.screen,
            settings.MAP_COLOR,
            map_rect,
        )

        for column in range(settings.GRID_COLUMNS + 1):
            x = column * settings.TILE_SIZE

            pygame.draw.line(
                self.screen,
                settings.GRID_COLOR,
                (x, settings.HUD_HEIGHT),
                (x, settings.SCREEN_HEIGHT - 1),
            )

        for row in range(settings.GRID_ROWS + 1):
            y = settings.HUD_HEIGHT + row * settings.TILE_SIZE

            pygame.draw.line(
                self.screen,
                settings.GRID_COLOR,
                (0, y),
                (settings.MAP_WIDTH - 1, y),
            )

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

        title = self.font.render(
            "Build Towers",
            True,
            settings.TEXT_COLOR,
        )

        self.screen.blit(
            title,
            (settings.MAP_WIDTH + 20, settings.HUD_HEIGHT + 20),
        )

    def render(self) -> None:
        """Render the current game state."""

        self.screen.fill(settings.BACKGROUND_COLOR)

        self.draw_map()
        self.draw_hud()
        self.draw_sidebar()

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
