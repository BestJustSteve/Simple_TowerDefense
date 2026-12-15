"""Tests for the Phase 6.1 artwork cache."""

from simple_tower_defense.ui.sprites import sprite


def test_sprite_dimensions():
    image = sprite("grass_0", 40)
    assert image is not None
    assert image.get_size() == (40, 40)


def test_missing_sprite():
    assert sprite("not_an_existing_asset", 40) is None


def test_sprite_cache():
    image = sprite("tower_arrow", 40)
    assert image is not None
    assert sprite("tower_arrow", 40) is image
