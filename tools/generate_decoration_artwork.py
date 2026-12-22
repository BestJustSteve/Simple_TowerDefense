"""Generate original transparent 40px pixel-art scenery using the existing Pygame dependency."""

from pathlib import Path

import pygame

ROOT = Path(__file__).resolve().parents[1]
PALETTES = {
    "grasslands": ("shrub", "stone", "flowers"),
    "woodlands": ("pine", "log", "mushrooms"),
    "desert": ("cactus", "sandstone", "scrub"),
    "frozen_highlands": ("snowpine", "ice", "snowrock"),
    "volcanic_wasteland": ("obsidian", "scorched", "cracks"),
}


def artwork(kind):
    tile = pygame.Surface((20, 20), pygame.SRCALPHA)

    def poly(color, points):
        pygame.draw.polygon(tile, color, points)

    def rect(color, bounds):
        pygame.draw.rect(tile, color, bounds)

    def line(color, start, end, width=1):
        pygame.draw.line(tile, color, start, end, width)

    def dot(color, point, radius=1):
        pygame.draw.circle(tile, color, point, radius)

    if kind != "cracks":
        pygame.draw.ellipse(tile, (15, 20, 23, 65), (3, 14, 15, 4))
    if kind in ("pine", "snowpine"):
        rect((88, 62, 44), (9, 12, 3, 5))
        dark, light = (37, 70, 49), (70, 115, 76)
        for y, width in ((8, 7), (5, 5), (2, 3)):
            poly(dark, [(10, y), (10 - width, y + 7), (10 + width, y + 7)])
            poly(light, [(10, y), (10 - width, y + 6), (10, y + 5)])
            if kind == "snowpine":
                poly((221, 238, 242), [(10, y), (10 - width + 1, y + 5), (10, y + 3)])
    elif kind in ("stone", "sandstone", "snowrock", "obsidian", "ice"):
        colors = {
            "stone": ((69, 84, 80), (116, 132, 117), (157, 165, 143)),
            "sandstone": ((134, 91, 58), (181, 126, 75), (221, 173, 109)),
            "snowrock": ((98, 132, 151), (162, 190, 200), (231, 244, 245)),
            "obsidian": ((32, 26, 38), (67, 55, 79), (116, 91, 119)),
            "ice": ((66, 133, 158), (121, 188, 213), (219, 246, 247)),
        }[kind]
        dark, mid, light = colors
        poly(dark, [(3, 14), (4, 9), (8, 5), (13, 6), (17, 11), (16, 15), (7, 17)])
        poly(mid, [(4, 9), (8, 5), (13, 6), (16, 11), (11, 13), (5, 12)])
        poly(light, [(5, 9), (8, 5), (13, 6), (10, 8)])
        if kind in ("obsidian", "ice"):
            poly(mid, [(9, 15), (8, 7), (11, 2), (15, 7), (14, 15)])
            poly(light, [(8, 7), (11, 2), (11, 11)])
    elif kind in ("shrub", "scrub"):
        dark, light = ((39, 89, 53), (99, 148, 71))
        if kind == "scrub":
            dark, light = ((123, 99, 52), (191, 157, 74))
        for x, y, r in ((6, 12, 4), (11, 10, 5), (15, 13, 3)):
            dot(dark, (x, y), r)
            dot(light, (x - 1, y - 2), max(1, r - 2))
    elif kind == "flowers":
        for x, y, color in (
            (6, 9, (229, 195, 77)),
            (12, 6, (235, 221, 193)),
            (15, 12, (212, 143, 163)),
        ):
            line((69, 126, 58), (x, y), (x - 1, 16))
            dot(color, (x, y), 2)
            dot((166, 113, 53), (x, y))
    elif kind == "log":
        poly((80, 52, 37), [(3, 12), (13, 5), (17, 8), (16, 12), (6, 17)])
        poly((133, 88, 53), [(3, 12), (13, 5), (17, 8), (7, 14)])
        dot((205, 164, 102), (5, 14), 3)
        dot((129, 91, 55), (5, 14), 1)
        line((75, 112, 56), (10, 9), (14, 7), 2)
    elif kind == "mushrooms":
        for x, y, r in ((6, 10, 3), (13, 7, 4), (15, 13, 2)):
            rect((222, 193, 148), (x - 1, y, 2, 5))
            dot((152, 67, 48), (x, y), r)
            rect((152, 67, 48), (x - r, y, 2 * r + 1, 2))
            dot((246, 207, 155), (x - 1, y - 1))
    elif kind == "cactus":
        rect((52, 100, 60), (8, 3, 5, 14))
        rect((86, 144, 73), (9, 3, 2, 13))
        line((52, 100, 60), (8, 11), (4, 11), 3)
        line((52, 100, 60), (4, 11), (4, 7), 3)
        line((52, 100, 60), (12, 9), (15, 9), 3)
        line((52, 100, 60), (15, 9), (15, 5), 3)
        dot((218, 150, 92), (10, 3))
    elif kind == "scorched":
        line((48, 33, 33), (10, 16), (10, 3), 3)
        line((78, 54, 45), (9, 10), (5, 6), 2)
        line((78, 54, 45), (11, 8), (15, 4), 2)
        line((113, 72, 48), (10, 16), (9, 4))
        dot((154, 89, 45), (15, 4))
    elif kind == "cracks":
        points = [(3, 14), (7, 10), (10, 12), (13, 7), (17, 5)]
        pygame.draw.lines(tile, (45, 26, 31), False, points, 3)
        pygame.draw.lines(tile, (174, 72, 37), False, points, 1)
        line((217, 117, 54), (10, 12), (13, 7))
        line((132, 57, 36), (7, 10), (5, 5))
    else:
        raise ValueError(kind)
    return pygame.transform.scale(tile, (40, 40))


def generate(destination):
    destination.mkdir(parents=True, exist_ok=True)
    paths = []
    for theme, kinds in PALETTES.items():
        for kind in kinds:
            path = destination / f"decoration_{theme}_{kind}.png"
            pygame.image.save(artwork(kind), str(path))
            paths.append(path)
    return paths


if __name__ == "__main__":
    print(f"Generated {len(generate(ROOT / 'assets' / 'images'))} decoration sprites.")
