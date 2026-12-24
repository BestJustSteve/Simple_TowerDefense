"""Menu screens and navigation for the tower defense game."""

from enum import Enum, auto

import pygame

from simple_tower_defense import settings
from simple_tower_defense.core import campaign, challenges, difficulty, endless


class Screen(Enum):
    MAIN = auto()
    EDITOR = auto()
    STATISTICS = auto()
    LEVELS = auto()
    MODE = auto()
    DIFFICULTY = auto()
    CHALLENGES = auto()
    RECORDS = auto()
    PLAYING = auto()
    PAUSED = auto()
    SETTINGS = auto()
    CONFIRM_RESTART = auto()
    RESULT = auto()


class Menu:
    def __init__(self, game):
        self.game = game
        self.return_screen = Screen.MAIN
        self.pending_map = settings.DEFAULT_MAP
        self.pending_mode = "Classic"
        self.challenge_difficulty = "Normal"
        self.pending_modifiers = ()
        self.records_mode = "Classic"
        self.records_page = 0
        self.pause_button = pygame.Rect(1100, 20, 150, 40)
        self.speed_button = pygame.Rect(920, 20, 160, 40)

    def go(self, screen):
        if screen == Screen.RECORDS and self.game.screen_state != Screen.RECORDS:
            self.records_page = 0
        self.game.screen_state = screen

    def open_settings(self):
        self.return_screen = self.game.screen_state
        self.go(Screen.SETTINGS)

    def toggle_fps(self):
        self.game.show_fps = not self.game.show_fps

    def quit(self):
        self.game.running = False

    def restart(self):
        self.game.reset_level(
            self.game.current_map, self.game.difficulty, self.game.game_mode, self.game.modifiers
        )
        self.game.save_checkpoint()

    def choose_mode(self, mode):
        self.pending_mode = mode
        self.go(Screen.LEVELS)

    def open_challenges(self):
        self.pending_modifiers = ()
        self.challenge_difficulty = "Normal"
        self.go(Screen.CHALLENGES)

    def toggle_modifier(self, key):
        ids = list(self.pending_modifiers)
        if key in ids:
            ids.remove(key)
        else:
            ids.append(key)
        self.pending_modifiers = challenges.normalize(ids)

    def cycle_challenge_difficulty(self):
        modes = tuple(difficulty.PROFILES)
        self.challenge_difficulty = modes[(modes.index(self.challenge_difficulty) + 1) % len(modes)]

    def start_challenge(self):
        if self.pending_modifiers:
            self.game.new_run(
                self.pending_map,
                self.challenge_difficulty,
                self.pending_mode,
                self.pending_modifiers,
            )

    def toggle_records_mode(self):
        self.records_mode = endless.MODES[
            (endless.MODES.index(self.records_mode) + 1) % len(endless.MODES)
        ]

    @property
    def records_page_count(self):
        return max(1, (len(difficulty.LEVELS) + 4) // 5)

    def move_records_page(self, direction):
        self.records_page = (self.records_page + direction) % self.records_page_count

    def visible_records(self):
        start = self.records_page * 5
        return list(difficulty.LEVELS.items())[start : start + 5]

    def choose_map(self, path):
        if self.pending_mode == "Campaign" and path.name not in campaign.unlocked_stages(
            self.game.store.read("records")
        ):
            return
        self.pending_map = path
        self.go(Screen.DIFFICULTY)

    def map_label(self, filename, name):
        if self.pending_mode != "Campaign":
            return self.game.level_label(settings.MAPS_DIRECTORY / filename, name)
        records = self.game.store.read("records")
        if filename not in campaign.unlocked_stages(records):
            return f"{name} (Locked)"
        return f"{name} ({campaign.stage_stars(records, filename)}/3 stars)"

    def campaign_summary(self):
        records = self.game.store.read("records")
        return (
            f"Level {campaign.player_level(records)} | "
            f"XP {campaign.experience(records)} | "
            f"Stages {campaign.completed_stages(records)}/{len(campaign.STAGES)} | "
            f"Towers {len(campaign.unlocked_towers(records))}/7"
        )

    def buttons(self):
        g = self.game
        state = g.screen_state
        if state == Screen.MAIN:
            return [
                ("Continue", g.continue_game),
                ("New Game", lambda: self.go(Screen.MODE)),
                ("Map Editor", lambda: self.go(Screen.EDITOR)),
                ("Settings", self.open_settings),
                ("Records", lambda: self.go(Screen.RECORDS)),
                ("Statistics / Achievements", g.statistics_screen.open),
                ("Quit", self.quit),
            ]
        if state == Screen.MODE:
            return [(mode, lambda mode=mode: self.choose_mode(mode)) for mode in endless.MODES] + [
                ("Back", lambda: self.go(Screen.MAIN))
            ]
        if state == Screen.LEVELS:
            return [
                (
                    self.map_label(filename, name),
                    lambda filename=filename: self.choose_map(settings.MAPS_DIRECTORY / filename),
                )
                for filename, name in difficulty.LEVELS.items()
            ] + [("Back", lambda: self.go(Screen.MODE))]
        if state == Screen.DIFFICULTY:
            items = [
                (mode, lambda mode=mode: g.new_run(self.pending_map, mode, self.pending_mode))
                for mode in difficulty.PROFILES
            ]
            if self.pending_mode != "Campaign":
                items.append(("Challenge modifiers", self.open_challenges))
            return items + [("Back", lambda: self.go(Screen.LEVELS))]
        if state == Screen.CHALLENGES:
            return [
                (
                    f"{rule.name}: {'ON' if key in self.pending_modifiers else 'OFF'}",
                    lambda key=key: self.toggle_modifier(key),
                )
                for key, rule in challenges.MODIFIERS.items()
            ] + [
                (f"Difficulty: {self.challenge_difficulty}", self.cycle_challenge_difficulty),
                ("Start challenge", self.start_challenge),
                ("Back", lambda: self.go(Screen.DIFFICULTY)),
            ]
        if state == Screen.RECORDS:
            return [
                (f"Mode: {self.records_mode}", self.toggle_records_mode),
                ("Previous", lambda: self.move_records_page(-1)),
                ("Next", lambda: self.move_records_page(1)),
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
                (f"Display: {g.display.mode_label} (F11)", g.display.toggle_fullscreen),
                (f"Resolution: {g.display.resolution_label} (F10)", g.display.cycle_resolution),
                ("Back", lambda: self.go(self.return_screen)),
            ]
        if state == Screen.CONFIRM_RESTART:
            return [("Restart", self.restart), ("Cancel", lambda: self.go(Screen.PAUSED))]
        if state == Screen.RESULT:
            if g.game_mode == "Campaign" and g.victory:
                return [
                    ("Campaign map", lambda: self.choose_mode("Campaign")),
                    ("Play again", self.restart),
                    ("Main menu", lambda: self.go(Screen.MAIN)),
                ]
            return [
                ("Play again", self.restart),
                ("New game", lambda: self.go(Screen.MODE)),
                ("Main menu", lambda: self.go(Screen.MAIN)),
            ]
        return []

    def layouts(self):
        if self.game.screen_state == Screen.SETTINGS:
            return [
                (
                    pygame.Rect(settings.SCREEN_WIDTH // 2 - 200, 270 + i * 49, 400, 43),
                    label,
                    action,
                )
                for i, (label, action) in enumerate(self.buttons())
            ]
        if self.game.screen_state == Screen.LEVELS:
            items = self.buttons()
            entries = items[:-1]
            rows = (len(entries) + 1) // 2
            step = min(62, 300 // max(1, rows))
            layouts = [
                (
                    pygame.Rect(165 + (i // rows) * 500, 275 + (i % rows) * step, 450, step - 8),
                    label,
                    action,
                )
                for i, (label, action) in enumerate(entries)
            ]
            label, action = items[-1]
            return layouts + [(pygame.Rect(460, 610, 360, 48), label, action)]
        if self.game.screen_state == Screen.CHALLENGES:
            return [
                (
                    pygame.Rect(165 + (i % 2) * 500, 275 + (i // 2) * 65, 450, 40)
                    if i < 8
                    else pygame.Rect(165 + (i % 2) * 500, 555, 450, 48),
                    label,
                    action,
                )
                for i, (label, action) in enumerate(self.buttons())
            ]
        if self.game.screen_state == Screen.RECORDS:
            return [
                (pygame.Rect(60 + i * 300, 263, 260, 44), label, action)
                for i, (label, action) in enumerate(self.buttons())
            ]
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
                Screen.LEVELS: Screen.MODE,
                Screen.MODE: Screen.MAIN,
                Screen.CONFIRM_RESTART: Screen.PAUSED,
                Screen.DIFFICULTY: Screen.LEVELS,
                Screen.CHALLENGES: Screen.DIFFICULTY,
                Screen.RECORDS: Screen.MAIN,
                Screen.RESULT: Screen.MAIN,
            }.get(state)
            if destination is not None:
                self.go(destination)
        elif (
            state == Screen.RECORDS
            and event.type == pygame.KEYDOWN
            and event.key in (pygame.K_LEFT, pygame.K_RIGHT)
        ):
            self.move_records_page(1 if event.key == pygame.K_RIGHT else -1)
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
            Screen.MODE: "Choose game mode",
            Screen.PAUSED: "Paused",
            Screen.SETTINGS: "Settings",
            Screen.DIFFICULTY: "Choose difficulty",
            Screen.CHALLENGES: "Challenge modifiers",
            Screen.RECORDS: "Level records",
            Screen.CONFIRM_RESTART: "Restart this level?",
            Screen.RESULT: "Victory!" if g.victory else "Game Over",
        }[state]
        font = pygame.font.Font(None, 68)
        text = font.render(title, True, settings.TEXT_COLOR)
        g.screen.blit(text, text.get_rect(center=(settings.SCREEN_WIDTH // 2, 150)))
        subtitle = {
            Screen.MAIN: "Build. Defend. Survive.",
            Screen.CONFIRM_RESTART: "Current progress will be lost.",
            Screen.RESULT: (f"Wave {g.wave_label()}   |   Lives: {g.lives}   |   Gold: {g.gold}"),
        }.get(state, "")
        if state == Screen.CHALLENGES:
            subtitle = (
                f"{difficulty.LEVELS[self.pending_map.name]} | {self.pending_mode} | "
                f"{len(self.pending_modifiers)} active"
            )
        elif state == Screen.LEVELS and self.pending_mode == "Campaign":
            subtitle = self.campaign_summary()
        elif state == Screen.RESULT and g.game_mode == "Campaign" and g.victory:
            subtitle = self.campaign_summary()
        elif state == Screen.RECORDS:
            subtitle = f"Page {self.records_page + 1}/{self.records_page_count}"
        text = g.font.render(subtitle, True, settings.TEXT_COLOR)
        g.screen.blit(text, text.get_rect(center=(settings.SCREEN_WIDTH // 2, 220)))
        if state in (Screen.MAIN, Screen.PAUSED, Screen.RESULT):
            notice = g.small_font.render(g.save_message, True, settings.TEXT_COLOR)
            g.screen.blit(notice, notice.get_rect(center=(settings.SCREEN_WIDTH // 2, 255)))
        if state == Screen.RECORDS:
            records = (g.store.read("records") or {}).get("levels", {})
            for i, (filename, name) in enumerate(self.visible_records()):
                for j, mode in enumerate(difficulty.PROFILES):
                    key = endless.record_key(filename, mode, self.records_mode)
                    record = records.get(key, {}) if isinstance(records, dict) else {}
                    if not isinstance(record, dict):
                        record = {}
                    status = (
                        "Survival"
                        if self.records_mode == "Endless"
                        else ("Won" if record.get("victory") else "Not won")
                    )
                    label = f"{mode}: {status} | W {record.get('waves', 0)}"
                    if self.records_mode == "Campaign":
                        label = f"{mode}: {record.get('stars', 0)}/3 stars"
                    score = f"Gold {record.get('winning_gold', 0)} | Kills {record.get('kills', 0)}"
                    x = 35 + j * 310
                    y = 350 + i * 66
                    g.draw_text(name, (x, y), small=True)
                    g.draw_text(label, (x, y + 20), small=True)
                    g.draw_text(score, (x, y + 40), small=True)
        if state == Screen.CHALLENGES:
            for i, rule in enumerate(challenges.MODIFIERS.values()):
                g.draw_text(
                    rule.description, (180 + (i % 2) * 500, 319 + (i // 2) * 65), small=True
                )
            record = challenges.best(
                g.store.read("records"),
                self.pending_map.name,
                self.challenge_difficulty,
                self.pending_mode,
                self.pending_modifiers,
            )
            if self.pending_modifiers:
                label = (
                    f"Personal best: {'Won' if record.get('victory') else 'Not won'}"
                    f" | Waves {record.get('waves', 0)} | Kills {record.get('kills', 0)}"
                    f" | Gold {record.get('winning_gold', 0)}"
                )
            else:
                label = "Select at least one modifier to start."
            text = g.small_font.render(label, True, settings.TEXT_COLOR)
            g.screen.blit(text, text.get_rect(center=(settings.SCREEN_WIDTH // 2, 630)))
        if state in (Screen.PAUSED, Screen.RESULT) and g.modifiers:
            g.draw_text("Active challenges", (50, 290))
            for i, key in enumerate(g.modifiers):
                g.draw_text(challenges.MODIFIERS[key].name, (50, 325 + i * 28), small=True)
        for index, (rect, label, _) in enumerate(self.layouts()):
            enabled = True
            if state == Screen.LEVELS and self.pending_mode == "Campaign":
                unlocked = campaign.unlocked_stages(g.store.read("records"))
                files = list(difficulty.LEVELS)
                enabled = index >= len(files) or files[index] in unlocked
            selected = rect.collidepoint(g.display.mouse_position())
            if state == Screen.CHALLENGES:
                keys = tuple(challenges.MODIFIERS)
                if index < len(keys):
                    selected = keys[index] in self.pending_modifiers
                elif label == "Start challenge":
                    enabled = bool(self.pending_modifiers)
            g.draw_button(rect, label, enabled=enabled, selected=selected)
