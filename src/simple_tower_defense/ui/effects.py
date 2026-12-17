"""Bounded, simulation-time visual effects; no gameplay mutations."""

from dataclasses import dataclass
from math import cos, sin, tau

import pygame


@dataclass(slots=True)
class Effect:
    kind: str
    position: pygame.Vector2
    color: tuple[int, int, int]
    duration: float
    remaining: float
    radius: float = 0.0
    end: pygame.Vector2 | None = None
    text: str = ""


class Effects:
    """Own short-lived combat visuals for a single level."""

    def __init__(self):
        self.items: list[Effect] = []

    def add(self, kind, position, color, duration=0.4, radius=0, end=None, text=""):
        if duration <= 0:
            return
        self.items.append(
            Effect(
                kind,
                pygame.Vector2(position),
                tuple(color),
                duration,
                duration,
                radius,
                pygame.Vector2(end) if end is not None else None,
                text,
            )
        )
        if len(self.items) > 400:
            del self.items[:-400]

    def update(self, dt):
        for effect in self.items:
            effect.remaining -= max(0.0, dt)
        self.items = [effect for effect in self.items if effect.remaining > 0]

    def impact(self, projectile):
        hits = projectile.visual_hits
        if not hits:
            return
        config = projectile.config
        kind = config.id if config else "arrow"
        color = config.color if config else (255, 220, 100)
        if config and config.splash_radius > 0:
            self.add("ring", hits[0][0], color, 0.45, config.splash_radius)
        if kind == "lightning":
            for first, second in zip(hits[:-1], hits[1:], strict=True):
                self.add("arc", first[0], (220, 190, 255), 0.2, end=second[0])
        for position, damage in hits:
            self.add("burst", position, color, 0.35, 22)
            self.add("text", position, (255, 220, 160), 0.65, text=f"-{damage:g}")
            if kind == "frost":
                self.add("ring", position, (150, 230, 255), 0.5, 25)

    def draw(self, screen, font):
        for effect in self.items:
            progress = 1 - effect.remaining / effect.duration
            pos = effect.position
            color = effect.color
            if effect.kind == "text":
                image = font.render(effect.text, True, color)
                image.set_alpha(int(255 * (1 - progress)))
                center = (int(pos.x), int(pos.y - 24 - 30 * progress))
                screen.blit(image, image.get_rect(center=center))
            elif effect.kind == "arc" and effect.end is not None:
                delta = effect.end - pos
                distance = delta.length()

                if distance <= 0.0001:
                    pygame.draw.circle(screen, color, pos, 3)
                    continue

                normal = pygame.Vector2(-delta.y, delta.x)
                normal *= 7.0 / distance

                points = [
                    pos,
                    pos + delta * 0.33 + normal,
                    pos + delta * 0.66 - normal,
                    effect.end,
                ]

                pygame.draw.lines(
                    screen,
                    color,
                    False,
                    points,
                    2,
                )
                points = [pos, pos + delta * 0.33 + normal, pos + delta * 0.66 - normal, effect.end]
                pygame.draw.lines(screen, color, False, points, 2)
            elif effect.kind == "ring":
                pygame.draw.circle(screen, color, pos, max(1, int(effect.radius * progress)), 2)
            else:
                for i in range(8):
                    angle = i * tau / 8
                    point = pos + pygame.Vector2(cos(angle), sin(angle)) * effect.radius * progress
                    pygame.draw.circle(screen, color, point, max(1, int(4 * (1 - progress))))
