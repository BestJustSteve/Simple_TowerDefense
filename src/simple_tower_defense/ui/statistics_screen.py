"""Paged statistics and achievement dashboard."""

import pygame

from simple_tower_defense import settings
from simple_tower_defense.core import custom_maps, statistics


class StatisticsScreen:
    def __init__(self, game):
        self.game = game
        self.page = 0
        self.pages = []
        self.notice = ""

    def open(self):
        from simple_tower_defense.ui.menu import Screen

        g = self.game
        self.page = 0
        self.notice = ""
        directory = g.store.directory / "custom_maps"
        maps = custom_maps.library(directory)
        records = g.store.read("records")
        try:
            earned = statistics.refresh(g.store, len(maps))
            data = statistics.load(g.store)
            if earned:
                self.notice = "Unlocked: " + statistics.titles(earned)
        except (OSError, ValueError) as error:
            self.notice = str(error)
            data = {
                "counts": statistics.counts({}, statistics.COUNTERS),
                "towers": statistics.tower_counts({}),
                "unlocked": [],
            }
        values = statistics.progress(data, records, len(maps))
        rows = [f"{key.replace('_', ' ').title()}: {value:,.0f}" for key, value in values.items()]
        self.pages = [("Lifetime statistics", rows)]
        towers = [
            f"{name.title()}: built {v['built']:,.0f} | upgraded {v['upgraded']:,.0f} | "
            f"sold {v['sold']:,.0f} | shots {v['shots']:,.0f} | damage {v['damage']:,.0f}"
            for name, v in data["towers"].items()
        ]
        self.pages.append(("Tower statistics", towers))
        achievements = []
        for key, title, description, metric, target in statistics.ACHIEVEMENTS:
            unlocked = key in data["unlocked"]
            current = target if unlocked else min(values[metric], target)
            status = "Unlocked" if unlocked else "Locked"
            achievements.append(f"{status} - {title}: {description} ({current:,.0f}/{target:,})")
        for start in range(0, len(achievements), 9):
            self.pages.append(("Achievements", achievements[start : start + 9]))
        scores = []
        for filename, diff, mode, record in statistics.custom_records(records):
            try:
                name = custom_maps.read_map(custom_maps.resolve(directory, filename))["name"]
            except (OSError, ValueError):
                name = "Missing map " + filename[7:19]
            scores.append(
                f"{name} [{filename[7:15]}] | {diff} {mode} | "
                f"W {record['waves']:,.0f} | "
                f"Kills {record['kills']:,.0f} | Gold {record['winning_gold']:,.0f}"
            )
        if not scores:
            scores = ["No custom battlefield results yet."]
        for start in range(0, len(scores), 12):
            self.pages.append(("Custom battlefield records", scores[start : start + 12]))
        g.screen_state = Screen.STATISTICS

    def buttons(self):
        from simple_tower_defense.ui.menu import Screen

        return [
            (pygame.Rect(160, 645, 260, 45), "Previous", lambda: self.move(-1)),
            (pygame.Rect(510, 645, 260, 45), "Next", lambda: self.move(1)),
            (pygame.Rect(860, 645, 260, 45), "Main menu", lambda: self.game.menu.go(Screen.MAIN)),
        ]

    def move(self, step):
        self.page = (self.page + step) % len(self.pages)

    def handle(self, event):
        from simple_tower_defense.ui.menu import Screen

        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                self.game.menu.go(Screen.MAIN)
            elif event.key == pygame.K_LEFT:
                self.move(-1)
            elif event.key == pygame.K_RIGHT:
                self.move(1)
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            for rect, _, action in self.buttons():
                if rect.collidepoint(event.pos):
                    action()
                    break

    def draw(self):
        g = self.game
        g.screen.fill(settings.BACKGROUND_COLOR)
        title, rows = self.pages[self.page]
        g.draw_text(title, (40, 30), settings.GOLD_COLOR)
        g.draw_text(f"Page {self.page + 1}/{len(self.pages)}", (1080, 30))
        g.draw_text(self.notice[:110], (40, 70), small=True)
        for i, row in enumerate(rows):
            g.draw_text(row[:125], (40, 110 + i * 28), small=True)
        for rect, label, _ in self.buttons():
            g.draw_button(rect, label)
