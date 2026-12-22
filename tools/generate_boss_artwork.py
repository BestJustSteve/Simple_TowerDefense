"""Generate original, transparent 32-pixel boss sprites."""

from pathlib import Path

import pygame

ROOT = Path(__file__).resolve().parents[1]


def aegis():
    image = pygame.Surface((32, 32), pygame.SRCALPHA)
    dark, bronze, gold = (53, 42, 33), (158, 121, 66), (245, 205, 123)
    pygame.draw.rect(image, dark, (6, 22, 9, 9))
    pygame.draw.rect(image, dark, (17, 22, 9, 9))
    pygame.draw.polygon(image, dark, [(2, 10), (8, 4), (24, 4), (30, 10), (28, 26), (4, 26)])
    pygame.draw.rect(image, bronze, (5, 10, 22, 14))
    pygame.draw.rect(image, gold, (6, 11, 5, 3))
    pygame.draw.rect(image, gold, (21, 11, 5, 3))
    pygame.draw.rect(image, dark, (10, 1, 12, 10))
    pygame.draw.rect(image, gold, (12, 3, 8, 4))
    pygame.draw.polygon(image, gold, [(9, 13), (23, 13), (23, 22), (16, 28), (9, 22)])
    pygame.draw.polygon(image, bronze, [(11, 15), (21, 15), (21, 21), (16, 25), (11, 21)])
    pygame.draw.line(image, gold, (16, 16), (16, 23), 2)
    return image


def tempest():
    image = pygame.Surface((32, 32), pygame.SRCALPHA)
    dark, blue, ice = (41, 52, 82), (93, 156, 202), (191, 241, 253)
    pygame.draw.polygon(
        image, dark, [(16, 1), (24, 6), (30, 19), (25, 29), (16, 25), (7, 29), (2, 19), (8, 6)]
    )
    pygame.draw.polygon(
        image, blue, [(16, 4), (22, 8), (27, 19), (23, 25), (16, 21), (9, 25), (5, 19), (10, 8)]
    )
    pygame.draw.polygon(image, ice, [(16, 3), (23, 13), (16, 23), (9, 13)])
    pygame.draw.rect(image, dark, (11, 10, 10, 4))
    pygame.draw.rect(image, (242, 255, 255), (12, 11, 2, 2))
    pygame.draw.rect(image, (242, 255, 255), (18, 11, 2, 2))
    pygame.draw.polygon(
        image, (255, 233, 132), [(17, 15), (13, 20), (17, 20), (15, 26), (22, 18), (18, 18)]
    )
    return image


def main():
    directory = ROOT / "assets" / "images"
    for kind, image in (("aegis", aegis()), ("tempest", tempest())):
        pygame.image.save(image, directory / f"enemy_{kind}.png")


if __name__ == "__main__":
    main()
