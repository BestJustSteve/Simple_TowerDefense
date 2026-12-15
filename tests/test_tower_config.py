"""Tests for tower configuration management."""

from dataclasses import FrozenInstanceError, replace

import pytest

from simple_tower_defense import settings
from simple_tower_defense.core.tower_config import load_tower_configs


def test_load_tower_configs() -> None:
    configs = load_tower_configs(settings.TOWERS_CONFIG)

    assert "arrow" in configs
    assert configs["arrow"].name == "Arrow Tower"
    assert configs["arrow"].cost == 50
    assert configs["arrow"].damage == 25
    assert configs["arrow"].range == 120.0


def test_invalid_tower_cost() -> None:
    config = load_tower_configs(settings.TOWERS_CONFIG)["arrow"]

    with pytest.raises(ValueError):
        replace(config, cost=-50)


def test_configuration_is_immutable() -> None:
    config = load_tower_configs(settings.TOWERS_CONFIG)["arrow"]

    with pytest.raises(FrozenInstanceError):
        config.cost = 100
