"""Pure ability-state and profile regression tests."""

import pytest

from simple_tower_defense.core import enemy_abilities as abilities


@pytest.mark.parametrize(
    "kind,threshold",
    [("guard", 5), ("tank", 6), ("healer", 7), ("boss", 10)],
)
def test_ability_unlock_boundaries(kind, threshold):
    assert abilities.profile_for(kind, threshold - 1) == abilities.NEUTRAL
    assert abilities.profile_for(kind, threshold) != abilities.NEUTRAL


def test_wave_configuration_does_not_mutate_baseline():
    baseline = {"guard": {"health": 220}, "grunt": {"health": 100}}
    result = abilities.configure_wave(baseline, 5)
    assert result["guard"]["health"] == 220
    assert result["guard"]["ability"].shield_fraction == 0.20
    assert "ability" not in result["grunt"]
    assert baseline["guard"] == {"health": 220}
    assert abilities.configure_wave(baseline, 4) == baseline


def test_shield_absorbs_and_spills_over():
    state = abilities.AbilityState(abilities.profile_for("guard", 5), 100)
    assert state.shield == 20
    assert state.absorb(12) == 0
    assert state.shield == 8
    assert state.absorb(15) == 7
    assert state.shield == 0
    assert state.absorb(10) == 10


def test_shield_state_independent():
    profile = abilities.profile_for("guard", 5)
    first = abilities.AbilityState(profile, 100)
    second = abilities.AbilityState(profile, 100)
    first.absorb(20)
    assert first.shield == 0 and second.shield == 20


def test_tank_slow_resistance():
    state = abilities.AbilityState(abilities.profile_for("tank", 6), 100)
    assert state.adjust_slow(0.55) == pytest.approx(0.775)


def test_regeneration_delay_and_partial_frame():
    state = abilities.AbilityState(abilities.profile_for("healer", 7), 100)
    state.absorb(50)
    assert state.regenerate(50, 100, 1.5) == 50
    assert state.regenerate(50, 100, 1.0) == pytest.approx(51)
    assert state.regenerate(51, 100, 2.0) == pytest.approx(55)
    state.absorb(1)
    assert state.regenerate(54, 100, 1.0) == 54


def test_regeneration_never_overheals_or_revives():
    state = abilities.AbilityState(abilities.profile_for("healer", 7), 100)
    assert state.regenerate(99, 100, 10) == 100
    assert state.regenerate(0, 100, 10) == 0
    assert state.regenerate(50, 100, -10) == 50


def test_boss_enrage_is_threshold_based():
    state = abilities.AbilityState(abilities.profile_for("boss", 10), 100)
    assert state.speed_multiplier(41, 100) == 1
    assert state.speed_multiplier(40, 100) == 1.25
    assert state.speed_multiplier(1, 100) == 1.25
    assert state.speed_multiplier(0, 100) == 1
    assert state.speed_multiplier(41, 100) == 1


def test_neutral_profile_preserves_old_rules():
    state = abilities.AbilityState(None, 100)
    assert state.shield == 0
    assert state.absorb(12) == 12
    assert state.adjust_slow(0.55) == 0.55
    assert state.regenerate(50, 100, 10) == 50
    assert state.speed_multiplier(20, 100) == 1
