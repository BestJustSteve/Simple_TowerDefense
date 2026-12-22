"""Difficulty profiles and level-specific wave selection."""

from simple_tower_defense import settings

# Starting gold, lives, enemy health, speed, spawn interval, wave bonus.
PROFILES = {
    "Easy": (1.4, 1.25, 0.75, 0.9, 1.1, 30),
    "Normal": (1.0, 1.0, 1.0, 1.0, 1.0, 20),
    "Hard": (0.9, 0.75, 1.25, 1.1, 0.9, 15),
    "Expert": (0.8, 0.5, 1.5, 1.2, 0.8, 10),
}
LEVELS = {
    "level_01.json": "The First Stand",
    "level_02.json": "Crossroads",
    "level_03.json": "Serpentine",
    "level_04.json": "Citadel",
    "level_05.json": "Switchback",
    "level_06.json": "Mosswood Trail",
    "level_07.json": "Dune Corridor",
    "level_08.json": "Frostline Pass",
    "level_09.json": "Ashen Divide",
    "level_10.json": "Ember Bastion",
}


def resources(board, mode):
    gold, lives, *_ = PROFILES[mode]
    return round(board.starting_gold * gold), round(board.starting_lives * lives)


def scale_enemies(enemies, mode):
    _, _, health, speed, _, _ = PROFILES[mode]
    return {
        kind: {
            **stats,
            "health": max(1, round(stats["health"] * health)),
            "speed": stats["speed"] * speed,
        }
        for kind, stats in enemies.items()
    }


def wave_path(map_path):
    if map_path.name in LEVELS and map_path.name not in ("level_01.json", "level_02.json"):
        return settings.DATA_DIRECTORY / f"waves_{map_path.stem}.json"
    return settings.WAVES_CONFIG
