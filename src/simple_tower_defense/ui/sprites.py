"""Cached artwork, route borders and layered entity rendering."""

from functools import lru_cache
from math import sin

import pygame

from simple_tower_defense import settings
from simple_tower_defense.core import themes


@lru_cache(maxsize=128)
def sprite(name: str, size: int) -> pygame.Surface | None:
    """Load and scale artwork once per name and size."""
    try:
        image = pygame.image.load(settings.ASSETS_DIRECTORY / "images" / f"{name}.png")
    except (OSError, pygame.error):
        return None
    return pygame.transform.scale(image, (size, size))


@lru_cache(maxsize=64)
def route_border(
    size: int, edges: tuple[bool, bool, bool, bool], color: themes.RGBA = themes.DEFAULT.shoulder
) -> pygame.Surface:
    """Shade exposed road edges (north, east, south, west), not connected tiles."""
    overlay = pygame.Surface((size, size), pygame.SRCALPHA)
    width = max(1, size // 12)
    strips = (
        (0, 0, size, width),
        (size - width, 0, width, size),
        (0, size - width, size, width),
        (0, 0, width, size),
    )
    for exposed, strip in zip(edges, strips, strict=True):
        if exposed:
            pygame.draw.rect(overlay, color, strip)
    return overlay


def draw_terrain(screen: pygame.Surface, game_map) -> None:
    """Retain original fallback terrain, then draw textures and route shoulders."""
    game_map.draw(screen)
    theme = getattr(game_map, "theme", themes.DEFAULT)
    size = game_map.tile_size
    path = set(game_map.path_tiles)
    primary = game_map.path
    spawns = getattr(game_map, "spawn_tiles", {tuple(primary[0])} if primary else set())
    exits = getattr(game_map, "exit_tiles", {tuple(primary[-1])} if primary else set())
    tile_routes = getattr(game_map, "tile_routes", {})
    for y in range(game_map.rows):
        for x in range(game_map.columns):
            position = (x, y)
            is_road = position in path
            kind = "path" if is_road else "grass"
            name = theme.terrain_asset(kind, (x * 17 + y * 31 + x * y) % 4)
            if position in spawns:
                name = "spawn"
            elif position in exits:
                name = "exit"
            image = sprite(name, size)
            dest = (x * size, settings.HUD_HEIGHT + y * size)
            if image is not None:
                screen.blit(image, dest)
            elif is_road and len(getattr(game_map, "routes", [])) > 1:
                color = theme.road
                if position in spawns:
                    color = settings.SPAWN_COLOR
                elif position in exits:
                    color = settings.EXIT_COLOR
                pygame.draw.rect(screen, color, (*dest, size, size))
            if is_road:
                road = tile_routes.get(position, path)
                edges = (
                    (x, y - 1) not in road,
                    (x + 1, y) not in road and position not in exits,
                    (x, y + 1) not in road,
                    (x - 1, y) not in road and position not in spawns,
                )
                screen.blit(route_border(size, edges, theme.shoulder), dest)


@lru_cache(maxsize=8)
def shadow(width: int, height: int) -> pygame.Surface:
    """Return a reusable translucent contact shadow."""
    surface = pygame.Surface((width, height), pygame.SRCALPHA)
    pygame.draw.ellipse(surface, (10, 19, 17, 65), surface.get_rect())
    inner = surface.get_rect().inflate(-4, -4)
    pygame.draw.ellipse(surface, (10, 19, 17, 115), inner)
    return surface


@lru_cache(maxsize=32)
def cardinal_rotation(image: pygame.Surface, angle: float) -> pygame.Surface:
    """Reuse exact orthogonal enemy rotations; arbitrary angles still rotate normally."""
    return pygame.transform.rotate(image, angle)


@lru_cache(maxsize=8)
def range_overlay(radius: int) -> pygame.Surface:
    """Reuse the exact translucent range graphic for a given integer radius."""
    overlay = pygame.Surface((2 * radius + 2, 2 * radius + 2), pygame.SRCALPHA)
    pygame.draw.circle(
        overlay,
        (*settings.TOWER_RANGE_COLOR, settings.TOWER_RANGE_ALPHA),
        (radius + 1, radius + 1),
        radius,
    )
    pygame.draw.circle(
        overlay, (*settings.TOWER_RANGE_COLOR, 160), (radius + 1, radius + 1), radius, 1
    )
    return overlay


def draw_tower_sprite(screen, tower) -> bool:
    """Draw base, shadow and recoil-aware turret; preserve missing art fallback."""
    base = sprite(f"tower_{tower.config.id}", 40)
    barrel = sprite(f"barrel_{tower.config.id}", 40)
    if base is None or barrel is None:
        return False
    center = (int(tower.position.x), int(tower.position.y))
    ground = shadow(38, 20)
    screen.blit(ground, ground.get_rect(center=(center[0] + 2, center[1] + 13)))
    screen.blit(base, base.get_rect(center=center))
    angle = tower.direction.angle_to(pygame.Vector2(0, -1)) if tower.direction else 0
    rotated = pygame.transform.rotate(barrel, angle)
    recoil = getattr(tower, "recoil", 0.0) / 0.12 * 5
    barrel_center = tower.position - tower.direction * recoil
    screen.blit(rotated, rotated.get_rect(center=barrel_center))
    return True


def draw_enemy_sprite(screen, enemy) -> bool:
    """Draw an archetype facing its next waypoint with its original walking motion."""
    image = sprite(f"enemy_{enemy.kind}", 32)
    if image is None:
        return False
    if 0 <= enemy.waypoint_index < len(enemy.waypoints):
        direction = enemy.waypoints[enemy.waypoint_index] - enemy.position
        if direction.length_squared():
            angle = direction.angle_to(pygame.Vector2(0, -1))
            if direction.x == 0 or direction.y == 0:
                image = cardinal_rotation(image, angle)
            else:
                image = pygame.transform.rotate(image, angle)
    center = (int(enemy.position.x), int(enemy.position.y))
    ground = shadow(28, 14)
    screen.blit(ground, ground.get_rect(center=(center[0] + 2, center[1] + 9)))
    bob = round(sin(getattr(enemy, "walk_distance", 0.0) / 5) * 2)
    screen.blit(image, image.get_rect(center=(center[0], center[1] + bob)))
    return True
