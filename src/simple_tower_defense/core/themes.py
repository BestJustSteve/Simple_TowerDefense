"""Cosmetic battlefield themes and safe, deterministic terrain asset names."""

from dataclasses import dataclass
from types import MappingProxyType

from simple_tower_defense import settings

RGB = tuple[int, int, int]
RGBA = tuple[int, int, int, int]
DEFAULT_ID = "grasslands"


@dataclass(frozen=True, slots=True)
class Theme:
    id: str
    label: str
    ground: RGB
    road: RGB
    grid: RGB
    shoulder: RGBA

    def terrain_asset(self, kind: str, variant: int) -> str:
        """Keep original grass/path names for the default, namespace all others."""
        if kind not in ("grass", "path") or type(variant) is not int or not 0 <= variant < 4:
            raise ValueError("Invalid terrain asset variant.")
        prefix = "" if self.id == DEFAULT_ID else f"{self.id}_"
        return f"{prefix}{kind}_{variant}"


THEMES = MappingProxyType(
    {
        DEFAULT_ID: Theme(
            DEFAULT_ID,
            "Grasslands",
            settings.MAP_COLOR,
            settings.PATH_COLOR,
            settings.GRID_COLOR,
            (46, 39, 32, 140),
        ),
        "woodlands": Theme(
            "woodlands",
            "Woodlands",
            (34, 65, 49),
            (120, 95, 67),
            (48, 79, 60),
            (29, 42, 30, 155),
        ),
        "desert": Theme(
            "desert",
            "Desert",
            (184, 146, 90),
            (135, 100, 62),
            (164, 128, 79),
            (87, 58, 38, 150),
        ),
        "frozen_highlands": Theme(
            "frozen_highlands",
            "Frozen Highlands",
            (182, 210, 221),
            (94, 130, 151),
            (155, 185, 200),
            (50, 78, 105, 150),
        ),
        "volcanic_wasteland": Theme(
            "volcanic_wasteland",
            "Volcanic Wasteland",
            (54, 46, 51),
            (112, 84, 74),
            (70, 58, 59),
            (35, 22, 24, 170),
        ),
    }
)
DEFAULT = THEMES[DEFAULT_ID]


def resolve(theme_id: object = DEFAULT_ID) -> Theme:
    """Accept only registered IDs; reject unknown names and malformed explicit values."""
    if not isinstance(theme_id, str) or theme_id not in THEMES:
        raise ValueError("Unknown battlefield theme. Use: " + ", ".join(THEMES))
    return THEMES[theme_id]


def for_map(data: dict) -> Theme:
    return resolve(data.get("theme", DEFAULT_ID))
