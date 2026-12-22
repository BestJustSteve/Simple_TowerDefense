"""Campaign progression derived from independent victory records."""

from simple_tower_defense.core import difficulty

STAGES = tuple(difficulty.LEVELS)
ORIGINAL_STAGES = tuple(f"level_{index:02}.json" for index in range(1, 6))
DIFFICULTIES = ("Easy", "Normal", "Hard", "Expert")
STARTING_TOWERS = ("arrow", "cannon", "frost")
REWARDS = ("rapid", "lightning", "sniper", "mortar")


def record_key(stage, difficulty):
    return f"{stage}:Campaign" if difficulty == "Normal" else f"{stage}:{difficulty}:Campaign"


def stars_for_victory(lives, starting_lives):
    """One star for victory, two for half lives, three for no lives lost."""
    if starting_lives <= 0 or not 0 < lives <= starting_lives:
        raise ValueError("Invalid victory lives.")
    return 3 if lives == starting_lives else 2 if 2 * lives >= starting_lives else 1


def stage_stars(records, stage):
    levels = records.get("levels", {}) if isinstance(records, dict) else {}
    if not isinstance(levels, dict):
        return 0
    best = 0
    for mode in DIFFICULTIES:
        record = levels.get(record_key(stage, mode), {})
        if isinstance(record, dict) and record.get("victory") is True:
            stars = record.get("stars", 0)
            if type(stars) is int and 1 <= stars <= 3:
                best = max(best, stars)
    return best


def completed_stages(records):
    count = 0
    for stage in STAGES:
        if not stage_stars(records, stage):
            break
        count += 1
    return count


def unlocked_stages(records):
    return STAGES[: min(len(STAGES), completed_stages(records) + 1)]


def unlocked_towers(records):
    return STARTING_TOWERS + REWARDS[: completed_stages(records)]


def experience(records):
    return 100 * sum(stage_stars(records, stage) for stage in STAGES)


def player_level(records):
    return 1 + experience(records) // 200
