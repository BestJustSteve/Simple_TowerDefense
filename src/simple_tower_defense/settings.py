"""Global game configuration."""

from typing import Final

# Application
TITLE: Final[str] = "Simple Tower Defense"
VERSION: Final[str] = "0.1.0"

# Display
SCREEN_WIDTH: Final[int] = 1280
SCREEN_HEIGHT: Final[int] = 720
FPS: Final[int] = 60

# Map
TILE_SIZE: Final[int] = 40
SIDEBAR_WIDTH: Final[int] = 240
HUD_HEIGHT: Final[int] = 80

MAP_WIDTH: Final[int] = SCREEN_WIDTH - SIDEBAR_WIDTH
MAP_HEIGHT: Final[int] = SCREEN_HEIGHT - HUD_HEIGHT

GRID_COLUMNS: Final[int] = MAP_WIDTH // TILE_SIZE
GRID_ROWS: Final[int] = MAP_HEIGHT // TILE_SIZE

# Colors
BACKGROUND_COLOR = (24, 28, 34)
MAP_COLOR = (42, 65, 45)
GRID_COLOR = (55, 78, 58)
SIDEBAR_COLOR = (32, 38, 48)
HUD_COLOR = (28, 33, 42)
TEXT_COLOR = (235, 235, 235)
GOLD_COLOR = (255, 215, 0)

# Gameplay
STARTING_GOLD: Final[int] = 250
STARTING_LIVES: Final[int] = 20
