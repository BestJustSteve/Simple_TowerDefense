"""Optional audio playback and session volume controls."""

import pygame

from simple_tower_defense import settings


class Audio:
    """Own mixer resources without requiring an audio device."""

    def __init__(self):
        self.master = 80
        self.music = 40
        self.effects = 70
        self.muted = False
        self.sounds = {}
        self.track = None
        self.state = None
        self.directory = settings.ASSETS_DIRECTORY / "sounds"
        self.available = False
        try:
            if not pygame.mixer.get_init():
                pygame.mixer.init()
            self.available = True
        except pygame.error:
            pass

    def volume(self, category):
        return 0.0 if self.muted else self.master * getattr(self, category) / 10000

    def cycle(self, category):
        if category not in ("master", "music", "effects"):
            raise ValueError("Unknown volume category")
        setattr(self, category, (getattr(self, category) + 10) % 110)
        self.refresh()

    def toggle_mute(self):
        self.muted = not self.muted
        self.refresh()

    def refresh(self):
        if self.available:
            pygame.mixer.music.set_volume(self.volume("music"))
            for sound in self.sounds.values():
                sound.set_volume(self.volume("effects"))

    def play(self, name):
        if not self.available or self.muted:
            return
        try:
            if name not in self.sounds:
                self.sounds[name] = pygame.mixer.Sound(str(self.directory / f"{name}.wav"))
            sound = self.sounds[name]
            sound.set_volume(self.volume("effects"))
            sound.play()
        except (pygame.error, OSError):
            pass

    def sync(self, state, victory=False):
        """Select music on screen transitions, not on every frame."""
        if not self.available or state == self.state:
            return
        self.state = state
        if state in ("PAUSED", "CONFIRM_RESTART", "SETTINGS"):
            pygame.mixer.stop()
            pygame.mixer.music.pause()
            return
        if state == "RESULT":
            pygame.mixer.stop()
            pygame.mixer.music.stop()
            self.track = None
            self.play("victory" if victory else "defeat")
            return
        track = "battle" if state == "PLAYING" else "menu"
        if track == self.track:
            pygame.mixer.music.unpause()
            return
        try:
            pygame.mixer.music.load(str(self.directory / f"{track}.wav"))
            pygame.mixer.music.set_volume(self.volume("music"))
            pygame.mixer.music.play(-1)
            self.track = track
        except (pygame.error, OSError):
            self.track = None
