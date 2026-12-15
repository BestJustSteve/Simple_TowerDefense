"""Menu screens and navigation for the tower defense game."""

from enum import Enum, auto

import pygame

from simple_tower_defense import settings


class Screen(Enum):
    MAIN = auto()
    LEVELS = auto()
    PLAYING = auto()
    PAUSED = auto()
    SETTINGS = auto()
    CONFIRM_RESTART = auto()
    RESULT = auto()


class Menu:
    def __init__(self, game):
        self.game = game
        self.return_screen = Screen.MAIN
        self.pause_button = pygame.Rect(1100, 20, 150, 40)
        self.speed_button = pygame.Rect(920, 20, 160, 40)

    def go(self, screen):
        self.game.screen_state = screen

    def open_settings(self):
        self.return_screen = self.game.screen_state
        self.go(Screen.SETTINGS)

    def toggle_fps(self):
        self.game.show_fps = not self.game.show_fps

    def quit(self):
        self.game.running = False

    def restart(self):
        self.game.reset_level(self.game.current_map)
        self.game.save_checkpoint()

    def buttons(self):
        g = self.game
        state = g.screen_state
        if state == Screen.MAIN:
            return [
                ("Continue", g.continue_game),
                ("New Game", lambda: self.go(Screen.LEVELS)),
                ("Settings", self.open_settings),
                ("Quit", self.quit),
            ]
        if state == Screen.LEVELS:
            return [
                (
                    g.level_label(settings.DEFAULT_MAP, "The First Stand"),
                    lambda: g.new_run(settings.DEFAULT_MAP),
                ),
                (
                    g.level_label(settings.MAPS_DIRECTORY / "level_02.json", "Crossroads"),
                    lambda: g.new_run(settings.MAPS_DIRECTORY / "level_02.json"),
                ),
                ("Back", lambda: self.go(Screen.MAIN)),
            ]
        if state == Screen.PAUSED:
            return [
                ("Resume", lambda: self.go(Screen.PLAYING)),
                ("Save Checkpoint", g.save_checkpoint),
                ("Restart level", lambda: self.go(Screen.CONFIRM_RESTART)),
                ("Settings", self.open_settings),
                ("Main menu (end run)", lambda: self.go(Screen.MAIN)),
            ]
        if state == Screen.SETTINGS:
            return [
                (f"Show FPS: {'On' if g.show_fps else 'Off'}", self.toggle_fps),
                (f"Master: {g.audio.master}%", lambda: g.audio.cycle("master")),
                (f"Music: {g.audio.music}%", lambda: g.audio.cycle("music")),
                (f"Effects: {g.audio.effects}%", lambda: g.audio.cycle("effects")),
                (f"Mute: {'On' if g.audio.muted else 'Off'}", g.audio.toggle_mute),
                ("Back", lambda: self.go(self.return_screen)),
            ]
        if state == Screen.CONFIRM_RESTART:
            return [("Restart", self.restart), ("Cancel", lambda: self.go(Screen.PAUSED))]
        if state == Screen.RESULT:
            return [
                ("Play again", self.restart),
                ("Level selection", lambda: self.go(Screen.LEVELS)),
                ("Main menu", lambda: self.go(Screen.MAIN)),
            ]
        return []

    def layouts(self):
        return [
            (pygame.Rect(settings.SCREEN_WIDTH // 2 - 180, 290 + i * 58, 360, 48), label, action)
            for i, (label, action) in enumerate(self.buttons())
        ]

    def handle(self, event):
        state = self.game.screen_state
        if event.type == pygame.KEYDOWN and event.key in (pygame.K_ESCAPE, pygame.K_p):
            destination = {
                Screen.PAUSED: Screen.PLAYING,
                Screen.SETTINGS: self.return_screen,
                Screen.LEVELS: Screen.MAIN,
                Screen.CONFIRM_RESTART: Screen.PAUSED,
                Screen.RESULT: Screen.MAIN,
            }.get(state)
            if destination is not None:
                self.go(destination)
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            for rect, _, action in self.layouts():
                if rect.collidepoint(event.pos):
                    action()
                    if state == Screen.SETTINGS:
                        self.game.save_preferences()
                    break

    def draw(self):
        g = self.game
        state = g.screen_state
        if state == Screen.PLAYING:
            return
        overlay = pygame.Surface(g.screen.get_size(), pygame.SRCALPHA)
        overlay.fill((12, 19, 28, 225))
        g.screen.blit(overlay, (0, 0))
        title = {
            Screen.MAIN: settings.TITLE,
            Screen.LEVELS: "Choose a battlefield",
            Screen.PAUSED: "Paused",
            Screen.SETTINGS: "Settings",
            Screen.CONFIRM_RESTART: "Restart this level?",
            Screen.RESULT: "Victory!" if g.victory else "Game Over",
        }[state]
        font = pygame.font.Font(None, 68)
        text = font.render(title, True, settings.TEXT_COLOR)
        g.screen.blit(text, text.get_rect(center=(settings.SCREEN_WIDTH // 2, 150)))
        subtitle = {
            Screen.MAIN: "Build. Defend. Survive.",
            Screen.CONFIRM_RESTART: "Current progress will be lost.",
            Screen.RESULT: (
                f"Wave {g.wave}/{len(g.waves)}   |   Lives: {g.lives}   |   Gold: {g.gold}"
            ),
        }.get(state, "")
        text = g.font.render(subtitle, True, settings.TEXT_COLOR)
        g.screen.blit(text, text.get_rect(center=(settings.SCREEN_WIDTH // 2, 220)))
        if state in (Screen.MAIN, Screen.PAUSED, Screen.RESULT):
            notice = g.small_font.render(g.save_message, True, settings.TEXT_COLOR)
            g.screen.blit(notice, notice.get_rect(center=(settings.SCREEN_WIDTH // 2, 255)))
        for rect, label, _ in self.layouts():
            g.draw_button(rect, label, selected=rect.collidepoint(pygame.mouse.get_pos()))
