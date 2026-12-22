"""Generate the original Phase 8.2 pixel tiles; no third-party tools required.

Only writes the 32 new theme-specific files, never the original Grasslands art.
Run from any directory: python tools/generate_theme_artwork.py
"""

import random
import struct
import zlib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SIZE = 20
SCALE = 2

# Each palette: base, shallow shadow, highlight, deep shadow, accent.
PALETTES = {
    "woodlands": {
        "grass": ((42, 71, 53), (35, 61, 46), (59, 88, 60), (29, 49, 38), (91, 103, 59)),
        "path": ((122, 98, 72), (109, 87, 66), (139, 113, 82), (91, 71, 54), (156, 128, 92)),
    },
    "desert": {
        "grass": (
            (190, 153, 100),
            (176, 139, 89),
            (209, 171, 115),
            (155, 119, 76),
            (225, 186, 132),
        ),
        "path": ((140, 105, 72), (125, 92, 64), (157, 122, 84), (111, 82, 59), (180, 144, 104)),
    },
    "frozen_highlands": {
        "grass": (
            (185, 210, 219),
            (169, 198, 211),
            (207, 226, 231),
            (145, 177, 194),
            (224, 237, 240),
        ),
        "path": ((100, 136, 154), (86, 121, 142), (122, 157, 172), (69, 102, 126), (149, 180, 193)),
    },
    "volcanic_wasteland": {
        "grass": ((59, 53, 59), (49, 44, 51), (73, 64, 65), (38, 34, 42), (137, 83, 55)),
        "path": ((113, 87, 78), (99, 76, 70), (132, 104, 92), (80, 62, 61), (151, 119, 97)),
    },
}


def line(tile, x, y, points, color):
    """Paint a small pixel motif, cropped to its tile."""
    for dx, dy in points:
        if 0 <= x + dx < SIZE and 0 <= y + dy < SIZE:
            tile[y + dy][x + dx] = color


def tile_pixels(theme, kind, variant):
    """Create a 20x20 logical tile; all variants share one bounded palette."""
    palette = PALETTES[theme][kind]
    rng = random.Random(8200 + 100 * list(PALETTES).index(theme) + 10 * (kind == "path") + variant)
    base, shade, light, dark, accent = palette
    tile = [
        [rng.choices((base, shade, light), (82, 10, 8))[0] for _ in range(SIZE)]
        for _ in range(SIZE)
    ]
    # Low-contrast clusters add texture without outlines or high-contrast boundaries.
    for _ in range(11):
        x, y = rng.randrange(SIZE), rng.randrange(SIZE)
        color = rng.choice((shade, light))
        line(tile, x, y, ((0, 0), (1, 0), (0, 1)), color)

    for _ in range(7 if kind == "grass" else 5):
        x, y = rng.randint(2, SIZE - 4), rng.randint(2, SIZE - 4)
        if theme == "woodlands" and kind == "grass":
            # Moss tufts and occasional fallen leaves, not obstacle-sized plants.
            line(tile, x, y, ((0, 1), (1, 1), (2, 1)), shade)
            line(tile, x, y, ((0, 0), (1, -1), (2, 0)), light)
            if rng.randrange(3) == 0:
                line(tile, x, y, ((1, 0),), accent)
        elif theme == "desert" and kind == "grass":
            # Broken wind-shaped sand ripples, with no tile-wide stripes.
            line(tile, x, y, ((-1, 0), (0, 0), (1, 0), (2, -1)), shade)
            line(tile, x, y, ((0, -1), (1, -1), (2, -2)), light)
        elif theme == "frozen_highlands":
            if kind == "grass":
                line(tile, x, y, ((0, 0), (1, 0), (0, 1)), light)
                line(tile, x, y, ((1, 1), (2, 0)), accent)
            else:
                # Small ice fractures; avoid marking them like impassable gaps.
                line(tile, x, y, ((0, 0), (1, 0), (1, 1), (2, 1)), shade)
                line(tile, x, y, ((0, -1), (1, -1)), light)
        elif theme == "volcanic_wasteland" and kind == "grass":
            # Ash, basalt chips and subdued mineral flecks, not animated lava.
            line(tile, x, y, ((0, 0), (1, 0), (1, 1)), dark)
            line(tile, x, y, ((0, -1), (1, -1)), light)
            if rng.randrange(4) == 0:
                line(tile, x, y, ((2, 0),), accent)
        else:
            # Packed earth or weathered stone: tiny pebble pairs.
            line(tile, x, y, ((0, 0), (1, 0)), shade)
            line(tile, x, y, ((0, -1),), light)
            if rng.randrange(4) == 0:
                line(tile, x, y, ((1, 1),), dark)
    return tile


def rgb_pixels(theme, kind, variant):
    """Expand logical pixels to native 40x40 RGB bytes using nearest-neighbor scaling."""
    result = bytearray()
    for row in tile_pixels(theme, kind, variant):
        expanded = bytes(channel for pixel in row for _ in range(SCALE) for channel in pixel)
        result.extend(expanded * SCALE)
    return bytes(result)


def png_bytes(pixels):
    """Encode opaque RGB PNG using standard-library compression and CRCs."""
    size = SIZE * SCALE

    def chunk(kind, data):
        payload = kind + data
        return struct.pack(">I", len(data)) + payload + struct.pack(">I", zlib.crc32(payload))

    stride = size * 3
    scanlines = b"".join(b"\x00" + pixels[i : i + stride] for i in range(0, len(pixels), stride))
    header = struct.pack(">IIBBBBB", size, size, 8, 2, 0, 0, 0)
    return (
        b"\x89PNG\r\n\x1a\n"
        + chunk(b"IHDR", header)
        + chunk(b"IDAT", zlib.compress(scanlines, 9))
        + chunk(b"IEND", b"")
    )


def generate(destination):
    """Restrict output to the registered new terrain names."""
    destination.mkdir(parents=True, exist_ok=True)
    paths = []
    for theme, kinds in PALETTES.items():
        for kind in kinds:
            for variant in range(4):
                path = destination / f"{theme}_{kind}_{variant}.png"
                path.write_bytes(png_bytes(rgb_pixels(theme, kind, variant)))
                paths.append(path)
    return paths


if __name__ == "__main__":
    result = generate(ROOT / "assets" / "images")
    print(f"Generated {len(result)} original 40x40 terrain textures.")
