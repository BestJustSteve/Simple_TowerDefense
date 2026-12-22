"""Persistent, idempotent completed-run statistics and achievements."""

import math
from uuid import UUID, uuid4

from simple_tower_defense.core import campaign

COUNTERS = (
    "kills",
    "waves",
    "built",
    "upgraded",
    "sold",
    "earned",
    "spent",
    "damage",
    "shots",
    "runs",
    "victories",
    "defeats",
    "custom_runs",
)
TOWER_COUNTERS = ("built", "upgraded", "sold", "damage", "shots")
TOWERS = ("arrow", "cannon", "frost", "lightning", "sniper", "rapid", "mortar")
ACHIEVEMENTS = (
    ("first_run", "First Battle", "Finish 1 run", "runs", 1),
    ("first_win", "Defender", "Win 1 run", "victories", 1),
    ("kills100", "Enemy Hunter", "Defeat 100 enemies", "kills", 100),
    ("kills1000", "Veteran Defender", "Defeat 1,000 enemies", "kills", 1000),
    ("damage10000", "Heavy Hitter", "Deal 10,000 damage", "damage", 10000),
    ("built25", "Builder", "Build 25 towers", "built", 25),
    ("upgraded20", "Engineer", "Upgrade 20 towers", "upgraded", 20),
    ("sold10", "Strategic Retreat", "Sell 10 towers", "sold", 10),
    ("earned10000", "Treasurer", "Earn 10,000 gold", "earned", 10000),
    ("spent10000", "Investor", "Spend 10,000 gold", "spent", 10000),
    ("survive10", "Survivor", "Complete 10 Endless waves on a built-in map", "survival", 10),
    (
        "survive25",
        "Against the Odds",
        "Complete 25 Endless waves on a built-in map",
        "survival",
        25,
    ),
    ("campaign1", "First Step", "Complete 1 Campaign stage", "stages", 1),
    ("campaign5", "Conqueror", "Complete the original 5 Campaign stages", "stages", 5),
    ("stars15", "Perfect Campaign", "Earn the original 15 Campaign stars", "original_stars", 15),
    ("creator", "Cartographer", "Save or import 1 custom map", "maps", 1),
    ("custom_play", "Playtester", "Finish 1 custom-map run", "custom_runs", 1),
)


def number(value):
    if type(value) in (int, float) and 0 <= value <= 10**30 and math.isfinite(value):
        return value
    return 0


def counts(data, keys):
    data = data if isinstance(data, dict) else {}
    return {key: number(data.get(key, 0)) for key in keys}


def tower_counts(data):
    data = data if isinstance(data, dict) else {}
    return {tower: counts(data.get(tower), TOWER_COUNTERS) for tower in TOWERS}


def new_run():
    return {"id": uuid4().hex, "counts": counts({}, COUNTERS), "towers": tower_counts({})}


def valid_id(value):
    try:
        return isinstance(value, str) and len(value) == 32 and UUID(value).hex == value
    except ValueError:
        return False


def restore_run(data):
    if not isinstance(data, dict) or not valid_id(data.get("id")):
        raise ValueError("Invalid statistics run ID.")
    return {
        "id": data["id"],
        "counts": counts(data.get("counts"), COUNTERS),
        "towers": tower_counts(data.get("towers")),
    }


def add(run, key, value=1, tower=None):
    value = number(value)
    run["counts"][key] += value
    if tower in TOWERS and key in TOWER_COUNTERS:
        run["towers"][tower][key] += value


def load(store):
    data = store.read("statistics")
    if data is None and (store.directory / "statistics.json").exists():
        raise ValueError("Statistics file unreadable; back it up before resetting.")
    data = data or {}
    ids = data.get("run_ids", [])
    unlocked = data.get("unlocked", [])
    return {
        "counts": counts(data.get("counts"), COUNTERS),
        "towers": tower_counts(data.get("towers")),
        "run_ids": list(dict.fromkeys(i for i in ids if valid_id(i)))
        if isinstance(ids, list)
        else [],
        "unlocked": [a[0] for a in ACHIEVEMENTS if isinstance(unlocked, list) and a[0] in unlocked],
    }


def progress(data, records, map_count):
    values = dict(data["counts"])
    levels = records.get("levels", {}) if isinstance(records, dict) else {}
    levels = levels if isinstance(levels, dict) else {}
    values["survival"] = max(
        (
            number(record.get("waves"))
            for key, record in levels.items()
            if isinstance(key, str)
            and key.endswith(":Endless")
            and key.split(":")[0] in campaign.STAGES
            and isinstance(record, dict)
        ),
        default=0,
    )
    values["stages"] = campaign.completed_stages(records)
    values["stars"] = campaign.experience(records) // 100
    values["original_stars"] = sum(
        campaign.stage_stars(records, stage) for stage in campaign.ORIGINAL_STAGES
    )
    values["maps"] = map_count
    return values


def award(data, records, map_count):
    values = progress(data, records, map_count)
    earned = [
        key
        for key, _, _, metric, target in ACHIEVEMENTS
        if values[metric] >= target and key not in data["unlocked"]
    ]
    data["unlocked"].extend(earned)
    return earned


def refresh(store, map_count):
    """Unlock historical record/library achievements without adding run totals."""
    data = load(store)
    earned = award(data, store.read("records"), map_count)
    if earned and not store.write("statistics", data):
        raise OSError("Could not save achievements.")
    return earned


def finish(store, run, victory, custom, map_count):
    """Aggregate one finished run once, even if a checkpoint is replayed."""
    run = restore_run(run)
    data = load(store)
    if run["id"] not in data["run_ids"]:
        for key in COUNTERS:
            if key not in ("runs", "victories", "defeats", "custom_runs"):
                data["counts"][key] += run["counts"][key]
        data["counts"]["runs"] += 1
        data["counts"]["victories" if victory else "defeats"] += 1
        data["counts"]["custom_runs"] += int(custom)
        for tower in TOWERS:
            for key in TOWER_COUNTERS:
                data["towers"][tower][key] += run["towers"][tower][key]
        data["run_ids"].append(run["id"])
    earned = award(data, store.read("records"), map_count)
    if not store.write("statistics", data):
        raise OSError("Could not save statistics.")
    return earned


def titles(ids):
    names = [title for key, title, _, _, _ in ACHIEVEMENTS if key in ids]
    return ", ".join(names[:2]) + (f" +{len(names) - 2} more" if len(names) > 2 else "")


def custom_records(records):
    """Return custom-map score rows without treating identifiers as paths."""
    levels = records.get("levels", {}) if isinstance(records, dict) else {}
    if not isinstance(levels, dict):
        return []
    result = []
    for key, record in levels.items():
        if not isinstance(key, str) or not isinstance(record, dict):
            continue
        filename, *parts = key.split(":")
        if not filename.startswith("custom_") or not filename.endswith(".json"):
            continue
        mode = "Endless" if "Endless" in parts else "Classic"
        difficulty = next((p for p in parts if p in campaign.DIFFICULTIES), "Normal")
        score = counts(record, ("waves", "kills", "winning_gold"))
        result.append((filename, difficulty, mode, score))
    return sorted(result, key=lambda row: row[:3])
