"""Versioned, atomic local game checkpoints and preferences."""

import json
import os
import tempfile
from pathlib import Path

from simple_tower_defense import settings
from simple_tower_defense.core import campaign, custom_maps, difficulty, endless, statistics
from simple_tower_defense.entities.tower import TARGETING


def save_directory():
    override = os.environ.get("SIMPLE_TOWER_DEFENSE_SAVE_DIR")
    if override:
        return Path(override)
    base = os.environ.get("LOCALAPPDATA") or os.environ.get("XDG_DATA_HOME")
    return (Path(base) if base else Path.home() / ".local/share") / "SimpleTowerDefense"


class Store:
    def __init__(self, directory=None):
        self.directory = Path(directory) if directory is not None else save_directory()

    def read(self, name):
        try:
            data = json.loads((self.directory / f"{name}.json").read_text(encoding="utf-8"))
            if isinstance(data, dict) and data.get("schema") == 1:
                return data
        except (OSError, ValueError):
            pass
        return None

    def write(self, name, data):
        path = self.directory / f"{name}.json"
        temporary = None
        try:
            self.directory.mkdir(parents=True, exist_ok=True)
            with tempfile.NamedTemporaryFile(
                mode="w", encoding="utf-8", dir=self.directory, delete=False
            ) as file:
                temporary = Path(file.name)
                json.dump({**data, "schema": 1}, file, indent=2, allow_nan=False)
                file.flush()
                os.fsync(file.fileno())
            os.replace(temporary, path)
            return True
        except (OSError, ValueError):
            return False
        finally:
            if temporary is not None:
                try:
                    temporary.unlink(missing_ok=True)
                except OSError:
                    pass

    def clear(self, name):
        try:
            (self.directory / f"{name}.json").unlink(missing_ok=True)
            return True
        except OSError:
            return False


def capture(game):
    if game.wave_active or game.enemies or game.spawner.is_active or game.game_over or game.victory:
        raise ValueError("Save between waves only.")
    return {
        "map": game.current_map.name,
        "statistics": game.run_statistics,
        "difficulty": game.difficulty,
        "game_mode": game.game_mode,
        "gold": game.gold,
        "lives": game.lives,
        "wave": game.wave,
        "kills": game.kills,
        "towers": [
            {
                "type": t.config.id,
                "tile": list(t.grid_position),
                "level": t.level,
                "targeting": t.targeting,
                "specialization": t.specialization,
            }
            for t in game.placement.towers.values()
        ],
    }


def integer(value, low, high):
    return isinstance(value, int) and not isinstance(value, bool) and low <= value <= high


def restore(game, data):
    """Validate a checkpoint before replacing any live game state."""
    from simple_tower_defense.core import custom_waves
    from simple_tower_defense.core.game_map import GameMap
    from simple_tower_defense.systems.placement import TowerPlacement

    try:
        mode = data.get("difficulty", "Normal")
        run = (
            statistics.restore_run(data["statistics"])
            if "statistics" in data
            else (statistics.new_run())
        )
        game_mode = data.get("game_mode", "Classic")
        if game_mode not in endless.MODES:
            return False
        if mode not in difficulty.PROFILES:
            return False
        if game_mode == "Campaign" and data["map"] not in campaign.unlocked_stages(
            game.store.read("records")
        ):
            return False
        if data["map"] in difficulty.LEVELS:
            path = settings.MAPS_DIRECTORY / data["map"]
        else:
            if game_mode == "Campaign":
                return False
            path = custom_maps.resolve(game.store.directory / "custom_maps", data["map"])
        board = GameMap(path)
        max_wave = (
            endless.MAX_WAVE
            if game_mode == "Endless"
            else len(
                custom_waves.for_map(
                    path,
                    difficulty.wave_path(path),
                    game.enemy_types,
                    game_mode,
                )
            )
        )
        if not (
            integer(data["gold"], 0, 10**9)
            and integer(data["lives"], 1, difficulty.resources(board, mode)[1])
            and integer(data["wave"], 1, max_wave)
            and integer(data["kills"], 0, 10**9)
            and isinstance(data["towers"], list)
        ):
            return False
        placement = TowerPlacement(board)
        for entry in data["towers"]:
            tile = entry["tile"]
            if not isinstance(tile, list) or len(tile) != 2:
                return False
            if not integer(tile[0], 0, board.columns - 1) or not integer(
                tile[1], 0, board.rows - 1
            ):
                return False
            if not integer(entry["level"], 1, 3):
                return False
            if game_mode == "Campaign" and entry["type"] not in campaign.unlocked_towers(
                game.store.read("records")
            ):
                return False
            config = game.tower_configs[entry["type"]]
            tower = placement.place(tuple(tile), config, config.cost)
            if tower is None:
                return False
            targeting = entry.get("targeting", "First")
            if targeting not in TARGETING:
                return False
            tower.targeting = targeting
            while tower.level < entry["level"]:
                tower.upgrade(tower.upgrade_cost)
            branch = entry.get("specialization")
            if branch is not None:
                cost = tower.specialization_cost
                if cost is None or not tower.specialize(branch, cost):
                    return False
    except (KeyError, TypeError, ValueError, OSError):
        return False
    game.reset_level(path, mode, game_mode)
    game.placement = placement
    game.gold = data["gold"]
    game.lives = data["lives"]
    game.wave = data["wave"]
    game.kills = data["kills"]
    game.run_statistics = run
    return True


def preferences(game):
    return {
        "show_fps": game.show_fps,
        "master": game.audio.master,
        "music": game.audio.music,
        "effects": game.audio.effects,
        "muted": game.audio.muted,
    }


def load_preferences(game, data):
    if not data:
        return
    for key in ("master", "music", "effects"):
        value = data.get(key)
        if integer(value, 0, 100) and value % 10 == 0:
            setattr(game.audio, key, value)
    if isinstance(data.get("muted"), bool):
        game.audio.muted = data["muted"]
    if isinstance(data.get("show_fps"), bool):
        game.show_fps = data["show_fps"]
    game.audio.refresh()


def record_result(store, game):
    records = store.read("records") or {}
    levels = records.get("levels")
    if not isinstance(levels, dict):
        levels = {}
    key = endless.record_key(game.current_map.name, game.difficulty, game.game_mode)
    previous = levels.get(key)
    if not isinstance(previous, dict):
        previous = {}
    completed = game.wave if game.victory else game.wave - 1

    def best(field, value):
        old = previous.get(field, 0)
        return max(old if integer(old, 0, 10**9) else 0, value)

    levels[key] = {
        "waves": best("waves", completed),
        "kills": best("kills", game.kills),
        "winning_gold": best("winning_gold", game.gold if game.victory else 0),
        "victory": previous.get("victory") is True or game.victory,
    }
    if game.game_mode == "Campaign":
        old_stars = previous.get("stars", 0)
        if not integer(old_stars, 0, 3):
            old_stars = 0
        earned = (
            campaign.stars_for_victory(
                game.lives, difficulty.resources(game.game_map, game.difficulty)[1]
            )
            if game.victory
            else 0
        )
        levels[key]["stars"] = max(old_stars, earned)
    return store.write("records", {"levels": levels})
