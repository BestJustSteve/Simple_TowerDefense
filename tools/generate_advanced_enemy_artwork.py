"""Generate the two original 32x32 transparent enemy sprites."""

from pathlib import Path

import pygame

ROOT = Path(__file__).resolve().parents[1]


def bulwark():
    image = pygame.Surface((32, 32), pygame.SRCALPHA)
    dark, plate, light = (49, 42, 34), (167, 126, 62), (242, 198, 108)
    pygame.draw.rect(image, dark, (8, 22, 7, 8))
    pygame.draw.rect(image, dark, (17, 22, 7, 8))
    pygame.draw.polygon(image, dark, [(4, 10), (9, 5), (23, 5), (28, 10), (26, 24), (6, 24)])
    pygame.draw.rect(image, plate, (7, 9, 18, 13))
    pygame.draw.rect(image, light, (9, 10, 14, 3))
    pygame.draw.rect(image, dark, (12, 3, 8, 8))
    pygame.draw.rect(image, (208, 177, 115), (13, 4, 6, 5))
    pygame.draw.polygon(image, (100, 80, 53), [(10, 14), (22, 14), (22, 21), (16, 25), (10, 21)])
    pygame.draw.line(image, light, (16, 15), (16, 22), 2)
    return image


def specter():
    image = pygame.Surface((32, 32), pygame.SRCALPHA)
    pygame.draw.polygon(
        image, (37, 64, 91), [(16, 2), (25, 10), (27, 21), (21, 29), (16, 25), (6, 29), (5, 13)]
    )
    pygame.draw.polygon(
        image, (95, 163, 203), [(16, 5), (23, 12), (24, 21), (20, 25), (16, 21), (9, 25), (8, 14)]
    )
    pygame.draw.polygon(image, (178, 231, 248), [(16, 6), (20, 12), (16, 18), (12, 12)])
    pygame.draw.rect(image, (28, 49, 72), (12, 11, 8, 3))
    pygame.draw.rect(image, (232, 251, 255), (13, 12, 2, 1))
    pygame.draw.rect(image, (232, 251, 255), (17, 12, 2, 1))
    return image


def main():
    directory = ROOT / "assets" / "images"
    for name, image in (("bulwark", bulwark()), ("specter", specter())):
        pygame.image.save(image, directory / f"enemy_{name}.png")


if __name__ == "__main__":
    main()
