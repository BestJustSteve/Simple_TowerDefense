"""Optional logical-canvas performance diagnostics while playing."""

import pygame


def draw_performance(game):
    (update_mean, update_p95), (render_mean, render_p95) = game.performance.summary()
    rect = pygame.Rect(8, 88, 320, 135)
    pygame.draw.rect(game.screen, (22, 30, 37), rect, border_radius=5)
    pygame.draw.rect(game.screen, (95, 128, 145), rect, 1, border_radius=5)
    lines = (
        f"Diagnostics (F3) | FPS {game.clock.get_fps():.0f}",
        f"Update: {update_mean:.2f} ms | p95 {update_p95:.2f}",
        f"Render: {render_mean:.2f} ms | p95 {render_p95:.2f}",
        f"Enemies: {len(game.enemies)} | Pending: {game.spawner.remaining_enemies}",
        f"Towers: {len(game.placement.towers)} | Shots: {len(game.projectiles)}",
        f"Effects: {len(game.effects.items)} | Samples: {len(game.performance.update_samples)}",
    )
    for i, line in enumerate(lines):
        game.draw_text(line, (rect.x + 8, rect.y + 7 + i * 20), small=True)
