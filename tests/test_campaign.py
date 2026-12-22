"""Regression tests for deterministic campaign progression."""

from simple_tower_defense.core import campaign, endless


def victory(stage, stars=3, difficulty="Normal"):
    return {campaign.record_key(stage, difficulty): {"victory": True, "stars": stars}}


def test_initial_unlocks():
    assert campaign.unlocked_stages(None) == campaign.STAGES[:1]
    assert campaign.unlocked_towers(None) == ("arrow", "cannon", "frost")
    assert campaign.player_level(None) == 1


def test_sequential_unlocks():
    records = {"levels": victory(campaign.STAGES[0])}
    assert campaign.unlocked_stages(records) == campaign.STAGES[:2]
    assert "rapid" in campaign.unlocked_towers(records)
    assert "mortar" not in campaign.unlocked_towers(records)
    records["levels"].update(victory(campaign.STAGES[2]))
    assert campaign.completed_stages(records) == 1


def test_full_campaign():
    records = {"levels": {}}
    for stage in campaign.STAGES:
        records["levels"].update(victory(stage))
    assert campaign.completed_stages(records) == len(campaign.STAGES) == 10
    assert len(campaign.unlocked_towers(records)) == 7
    assert campaign.experience(records) == 3000
    assert campaign.player_level(records) == 16


def test_star_thresholds():
    assert campaign.stars_for_victory(20, 20) == 3
    assert campaign.stars_for_victory(10, 20) == 2
    assert campaign.stars_for_victory(9, 20) == 1
    assert campaign.stars_for_victory(12, 25) == 1


def test_best_stars_not_cumulative():
    stage = campaign.STAGES[0]
    records = {"levels": {**victory(stage, 2), **victory(stage, 3, "Hard")}}
    assert campaign.experience(records) == 300
    assert campaign.stage_stars(records, stage) == 3


def test_legacy_and_invalid_records_do_not_unlock():
    stage = campaign.STAGES[0]
    records = {
        "levels": {
            stage: {"victory": True, "stars": 3},
            campaign.record_key(stage, "Normal"): {"victory": True, "stars": True},
        }
    }
    assert campaign.completed_stages(records) == 0
    assert campaign.experience(records) == 0
    assert endless.record_key(stage, "Hard", "Campaign") == campaign.record_key(stage, "Hard")
