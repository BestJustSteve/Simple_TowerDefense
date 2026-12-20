"""Presentation-only button styling shared by the battlefield and menu."""

import pygame


def draw_styled_button(screen, font, rect, label, enabled=True, selected=False):
    """Retain the existing rectangle while distinguishing button states."""
    if not enabled:
        fill, edge, ink = (40, 48, 53), (70, 79, 84), (152, 164, 168)
    elif selected:
        fill, edge, ink = (41, 91, 91), (111, 211, 190), (245, 255, 251)
    else:
        fill, edge, ink = (35, 54, 67), (87, 119, 132), (232, 243, 245)
    pygame.draw.rect(screen, fill, rect, border_radius=6)
    pygame.draw.rect(screen, edge, rect, 1, border_radius=6)
    if selected and enabled and rect.width >= 10 and rect.height >= 10:
        pygame.draw.rect(
            screen, edge, (rect.x + 3, rect.y + 5, 3, rect.height - 10), border_radius=1
        )
    text = font.render(label, True, ink)
    # Clip labels to the existing hitbox, rather than changing input/layout.
    previous = screen.get_clip()
    screen.set_clip(previous.clip(rect.inflate(-6, -2)))
    try:
        screen.blit(text, text.get_rect(center=rect.center))
    finally:
        screen.set_clip(previous)
