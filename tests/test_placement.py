"""Tests for tower placement validation."""

import pytest

from simple_tower_defense import settings
from simple_tower_defense.core.game_map import GameMap
from simple_tower_defense.core.tower_config import (
    TowerConfig,
    load_tower_configs,
)
from simple_tower_defense.systems.placement import TowerPlacement


@pytest.fixture
def placement() -> TowerPlacement:
    """Create a placement system for testing."""

    return TowerPlacement(GameMap(settings.DEFAULT_MAP))


@pytest.fixture
def config() -> TowerConfig:
    """Load the Arrow Tower configuration."""

    return load_tower_configs(settings.TOWERS_CONFIG)["arrow"]


def test_valid_tower_placement(
    placement: TowerPlacement,
    config: TowerConfig,
) -> None:
    tower = placement.place(
        (0, 0),
        config,
        available_gold=250,
    )

    assert tower is not None
    assert placement.is_occupied((0, 0))
    assert placement.get_tower((0, 0)) is tower


def test_invalid_tower_locations(
    placement: TowerPlacement,
    config: TowerConfig,
) -> None:
    assert not placement.can_place((0, 3), config, 250)

    assert not placement.can_place((-1, 0), config, 250)

    assert not placement.can_place((26, 16), config, 250)


def test_placement_purchase_restrictions(
    placement: TowerPlacement,
    config: TowerConfig,
) -> None:
    assert placement.place((0, 0), config, 49) is None

    assert placement.place((0, 0), config, 50) is not None

    assert placement.place((0, 0), config, 250) is None

    assert len(placement.towers) == 1
