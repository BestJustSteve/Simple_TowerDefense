"""Cached artwork and terrain rendering; missing files retain simple graphics."""

from functools import lru_cache
from math import sin

import pygame

from simple_tower_defense import settings


@lru_cache(maxsize=128)
def sprite(name: str, size: int) -> pygame.Surface | None:
    """Load and scale artwork once per name and size."""
    try:
        image = pygame.image.load(settings.ASSETS_DIRECTORY / "images" / f"{name}.png")
    except (OSError, pygame.error):
        return None
    return pygame.transform.scale(image, (size, size))


def draw_terrain(screen: pygame.Surface, game_map) -> None:
    """Overlay textured tiles on the original map, retaining its fallback colors."""
    game_map.draw(screen)
    size = game_map.tile_size
    for y in range(game_map.rows):
        for x in range(game_map.columns):
            position = (x, y)
            kind = "path" if position in game_map.path_tiles else "grass"
            name = f"{kind}_{(x * 17 + y * 31 + x * y) % 4}"
            if position == game_map.path[0]:
                name = "spawn"
            elif position == game_map.path[-1]:
                name = "exit"
            image = sprite(name, size)
            if image is not None:
                screen.blit(image, (x * size, settings.HUD_HEIGHT + y * size))


def draw_tower_sprite(screen, tower) -> bool:
    """Draw a base and rotating turret; return false if either is missing."""
    base = sprite(f"tower_{tower.config.id}", 40)
    barrel = sprite(f"barrel_{tower.config.id}", 40)
    if base is None or barrel is None:
        return False
    center = (int(tower.position.x), int(tower.position.y))
    screen.blit(base, base.get_rect(center=center))
    angle = tower.direction.angle_to(pygame.Vector2(0, -1))
    rotated = pygame.transform.rotate(barrel, angle)
    recoil = getattr(tower, "recoil", 0.0) / 0.12 * 5
    barrel_center = tower.position - tower.direction * recoil
    screen.blit(rotated, rotated.get_rect(center=barrel_center))
    return True


def draw_enemy_sprite(screen, enemy) -> bool:
    """Render the configured archetype, facing its next waypoint."""
    image = sprite(f"enemy_{enemy.kind}", 32)
    if image is None:
        return False
    direction = enemy.waypoints[enemy.waypoint_index] - enemy.position
    if direction.length_squared():
        image = pygame.transform.rotate(image, direction.angle_to(pygame.Vector2(0, -1)))
    center = (int(enemy.position.x), int(enemy.position.y))
    bob = round(sin(getattr(enemy, "walk_distance", 0.0) / 5) * 2)
    screen.blit(image, image.get_rect(center=(center[0], center[1] + bob)))
    return True
