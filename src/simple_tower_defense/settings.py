"""Global game configuration."""

from pathlib import Path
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

# Project paths
PROJECT_ROOT: Final[Path] = Path(__file__).resolve().parents[2]
ASSETS_DIRECTORY: Final[Path] = PROJECT_ROOT / "assets"
DATA_DIRECTORY: Final[Path] = PROJECT_ROOT / "data"
MAPS_DIRECTORY: Final[Path] = DATA_DIRECTORY / "maps"

DEFAULT_MAP: Final[Path] = MAPS_DIRECTORY / "level_01.json"

# Map colors
PATH_COLOR = (170, 145, 105)
SPAWN_COLOR = (75, 155, 85)
EXIT_COLOR = (180, 65, 65)

# Enemy colors
ENEMY_COLOR = (200, 75, 75)
HEALTH_COLOR = (85, 200, 85)
HEALTH_BACKGROUND_COLOR = (60, 60, 60)

# Enemy defaults
ENEMY_HEALTH: Final[int] = 100
ENEMY_SPEED: Final[float] = 100.0
ENEMY_RADIUS: Final[int] = 12
ENEMY_REWARD: Final[int] = 10
ENEMY_SPAWN_INTERVAL: Final[float] = 1.5
