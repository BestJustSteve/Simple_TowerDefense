"""Tests for optional audio and volume controls."""

import pygame
import pytest

from simple_tower_defense.ui.audio import Audio


@pytest.fixture
def silent_audio(monkeypatch):
    def fail():
        raise pygame.error("No audio device")

    monkeypatch.setattr(pygame.mixer, "get_init", lambda: None)
    monkeypatch.setattr(pygame.mixer, "init", fail)
    return Audio()


def test_missing_device(silent_audio):
    assert not silent_audio.available
    silent_audio.play("arrow")
    silent_audio.sync("PLAYING")


def test_volume_multiplication(silent_audio):
    assert silent_audio.volume("music") == pytest.approx(0.32)
    assert silent_audio.volume("effects") == pytest.approx(0.56)


def test_mute_preserves_volume(silent_audio):
    silent_audio.toggle_mute()
    assert silent_audio.volume("music") == 0
    silent_audio.toggle_mute()
    assert silent_audio.volume("music") == pytest.approx(0.32)


def test_volume_cycles(silent_audio):
    silent_audio.master = 100
    silent_audio.cycle("master")
    assert silent_audio.master == 0
    silent_audio.cycle("master")
    assert silent_audio.master == 10


def test_invalid_category(silent_audio):
    with pytest.raises(ValueError):
        silent_audio.cycle("invalid")
