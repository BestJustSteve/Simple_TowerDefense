"""Graphics-only regression tests that do not require a visible window."""

from types import SimpleNamespace

import pygame

from simple_tower_defense import settings
from simple_tower_defense.ui import battlefield_style, sprites


def test_replacement_artwork_loads():
    towers = ("arrow", "cannon", "frost", "lightning", "sniper", "rapid", "mortar")
    enemies = ("grunt", "runner", "tank", "healer", "boss", "guard")
    names = [f"{kind}_{i}" for kind in ("grass", "path") for i in range(4)]
    names += ["spawn", "exit"]
    names += [f"{kind}_{name}" for name in towers for kind in ("tower", "barrel")]
    names += [f"enemy_{name}" for name in enemies]
    for name in names:
        size = 32 if name.startswith("enemy_") else 40
        image = sprites.sprite(name, size)
        assert image is not None, name
        assert image.get_size() == (size, size)


def test_route_border_only_shades_exposed_edges():
    border = sprites.route_border(40, (True, False, False, True))
    assert border.get_at((20, 0)).a > 0
    assert border.get_at((0, 20)).a > 0
    assert border.get_at((39, 20)).a == 0
    assert border.get_at((20, 39)).a == 0
    assert border.get_at((20, 20)).a == 0
    assert sprites.route_border(40, (True, False, False, True)) is border


def test_terrain_preserves_fallback_when_art_missing(monkeypatch):
    screen = pygame.Surface((120, settings.HUD_HEIGHT + 40))
    game_map = SimpleNamespace(
        tile_size=40,
        rows=1,
        columns=3,
        path_tiles={(0, 0), (1, 0), (2, 0)},
        path=[(0, 0), (2, 0)],
        draw=lambda target: target.fill((200, 100, 50)),
    )
    monkeypatch.setattr(sprites, "sprite", lambda *_: None)
    sprites.draw_terrain(screen, game_map)
    assert screen.get_at((60, settings.HUD_HEIGHT + 20))[:3] == (200, 100, 50)


def test_tower_sprite_fallback(monkeypatch):
    screen = pygame.Surface((80, 80))
    tower = SimpleNamespace(config=SimpleNamespace(id="arrow"))
    monkeypatch.setattr(sprites, "sprite", lambda *_: None)
    assert not sprites.draw_tower_sprite(screen, tower)


def test_enemy_at_waypoint_and_route_end():
    screen = pygame.Surface((80, 80))
    enemy = SimpleNamespace(
        kind="grunt",
        position=pygame.Vector2(40, 40),
        waypoints=[pygame.Vector2(40, 40)],
        waypoint_index=0,
        walk_distance=0.0,
    )
    assert sprites.draw_enemy_sprite(screen, enemy)
    enemy.waypoint_index = 1
    assert sprites.draw_enemy_sprite(screen, enemy)
    assert enemy.position == pygame.Vector2(40, 40)


def test_button_states_preserve_clip_and_hitbox():
    pygame.font.init()
    screen = pygame.Surface((200, 100))
    font = pygame.font.Font(None, 20)
    clip = pygame.Rect(5, 5, 190, 90)
    rect = pygame.Rect(20, 20, 160, 40)
    before = rect.copy()
    screen.set_clip(clip)
    colors = []
    for enabled, selected in ((True, False), (True, True), (False, True)):
        battlefield_style.draw_styled_button(screen, font, rect, "Build", enabled, selected)
        colors.append(screen.get_at((30, 30)))
        assert screen.get_clip() == clip
        assert rect == before
    assert len({tuple(color) for color in colors}) == 3
