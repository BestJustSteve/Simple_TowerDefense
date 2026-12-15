"""Keep all automated tests away from real player data."""

import pytest


@pytest.fixture(autouse=True)
def isolate_player_data(tmp_path, monkeypatch):
    monkeypatch.setenv("SIMPLE_TOWER_DEFENSE_SAVE_DIR", str(tmp_path / "player"))
