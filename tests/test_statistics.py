"""Statistics rules, aggregation and persistence without Pygame."""

import copy
import json

import pytest

from simple_tower_defense.core import campaign, statistics


class Store:
    def __init__(self, directory):
        self.directory = directory
        self.fail = False

    def read(self, name):
        path = self.directory / f"{name}.json"
        try:
            return json.loads(path.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            return None

    def write(self, name, data):
        if self.fail:
            return False
        (self.directory / f"{name}.json").write_text(json.dumps(data), encoding="utf-8")
        return True


@pytest.fixture
def store(tmp_path):
    return Store(tmp_path)


def test_new_run_is_independent():
    first, second = statistics.new_run(), statistics.new_run()
    statistics.add(first, "built", tower="arrow")
    assert first["id"] != second["id"]
    assert second["counts"]["built"] == 0
    assert first["towers"]["arrow"]["built"] == 1


def test_aggregate_two_distinct_runs(store):
    for victory in (True, False):
        run = statistics.new_run()
        statistics.add(run, "kills", 12)
        statistics.add(run, "damage", 12.5, "rapid")
        statistics.finish(store, run, victory, False, 0)
    result = statistics.load(store)
    assert result["counts"]["runs"] == 2
    assert result["counts"]["victories"] == result["counts"]["defeats"] == 1
    assert result["counts"]["kills"] == 24
    assert result["towers"]["rapid"]["damage"] == 25


def test_checkpoint_replay_is_idempotent(store):
    run = statistics.new_run()
    statistics.add(run, "kills", 100)
    snapshot = copy.deepcopy(run)
    earned = statistics.finish(store, run, True, False, 0)
    assert "kills100" in earned
    assert not statistics.finish(store, snapshot, True, False, 0)
    assert statistics.load(store)["counts"]["kills"] == 100


def test_run_round_trip():
    run = statistics.new_run()
    statistics.add(run, "damage", 4.25, "mortar")
    assert statistics.restore_run(json.loads(json.dumps(run))) == run


def test_invalid_run_id():
    with pytest.raises(ValueError):
        statistics.restore_run({"id": "../invalid"})


def test_invalid_numbers_are_ignored():
    run = statistics.new_run()
    for value in (-1, float("nan"), float("inf"), True, "10", 10**100):
        statistics.add(run, "damage", value, "arrow")
    assert run["counts"]["damage"] == 0
    assert run["towers"]["arrow"]["damage"] == 0


def test_legacy_records_unlock_campaign_and_survival(store):
    levels = {
        campaign.record_key(stage, "Normal"): {"victory": True, "stars": 3}
        for stage in campaign.STAGES
    }
    levels["level_01.json:Hard:Endless"] = {"waves": 25}
    store.write("records", {"levels": levels})
    earned = statistics.refresh(store, 0)
    assert {"campaign1", "campaign5", "stars15", "survive10", "survive25"} <= set(earned)
    assert statistics.load(store)["counts"]["runs"] == 0


def test_custom_records_cannot_unlock_survival(store):
    store.write("records", {"levels": {"custom_example.json:Endless": {"waves": 100}}})
    assert statistics.refresh(store, 1) == ["creator"]
    assert not statistics.refresh(store, 0)
    assert "creator" in statistics.load(store)["unlocked"]
    assert statistics.custom_records(store.read("records"))[0][2] == "Endless"


def test_failed_write_can_be_retried(store):
    run = statistics.new_run()
    store.fail = True
    with pytest.raises(OSError):
        statistics.finish(store, run, False, True, 0)
    store.fail = False
    assert "custom_play" in statistics.finish(store, run, False, True, 0)
    assert statistics.load(store)["counts"]["custom_runs"] == 1


def test_corrupt_stats_file_is_not_overwritten(store):
    path = store.directory / "statistics.json"
    path.write_text("{", encoding="utf-8")
    with pytest.raises(ValueError):
        statistics.finish(store, statistics.new_run(), False, False, 0)
    assert path.read_text(encoding="utf-8") == "{"
