"""Survival mode regression coverage."""

import pytest

from simple_tower_defense.core.endless import generate_wave, record_key, scale_health


def test_first_wave():
    assert generate_wave(1).enemies == ("grunt",) * 5


def test_boss_cadence_and_unlocks():
    assert "boss" not in generate_wave(4).enemies
    assert generate_wave(5).enemies.count("boss") == 1
    assert generate_wave(10).enemies.count("boss") == 2
    assert "healer" in generate_wave(6).enemies


def test_bounded_wave():
    wave = generate_wave(10000)
    assert len(wave.enemies) <= 157
    assert wave.interval == pytest.approx(0.35)
    with pytest.raises(ValueError):
        generate_wave(0)


def test_health_scaling_is_nonmutating():
    base = {"grunt": {"health": 100, "speed": 100}}
    assert scale_health(base, 11)["grunt"]["health"] == 220
    assert base["grunt"]["health"] == 100
    assert scale_health(base, 11)["grunt"]["speed"] == 100


def test_record_keys():
    assert record_key("level_01.json", "Normal") == "level_01.json"
    assert record_key("level_01.json", "Hard", "Endless") == "level_01.json:Hard:Endless"
