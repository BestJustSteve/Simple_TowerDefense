"""Modal wave editor embedded in the existing logical map editor canvas."""

from copy import deepcopy

import pygame

from simple_tower_defense import settings
from simple_tower_defense.core import custom_waves as waves


class WaveEditor:
    def __init__(self, editor):
        self.editor = editor
        self.open = False
        self.saved = None
        self.draft = None
        self.wave_index = 0
        self.group_index = 0
        self.message = ""

    def load(self, raw):
        self.saved = waves.validate(raw) if raw is not None else None

    def begin(self):
        self.draft = deepcopy(self.saved)
        self.wave_index = self.group_index = 0
        self.message = "Edits are applied to your map draft, not to a saved map."
        self.open = True

    def close(self, apply=False):
        if apply:
            self.saved = waves.validate(self.draft) if self.draft is not None else None
            self.editor.message = "Wave settings applied. Save map to keep them."
        self.open = False
        self.draft = None

    @property
    def wave(self):
        return self.draft[self.wave_index]

    @property
    def group(self):
        return self.wave["groups"][self.group_index]

    def custom(self):
        self.draft = [waves.new_wave()]
        self.wave_index = self.group_index = 0
        self.message = "Custom Classic waves enabled."

    def default(self):
        self.draft = None
        self.wave_index = self.group_index = 0
        self.message = "Default Classic waves selected."

    def use_original(self):
        self.draft = waves.read(settings.WAVES_CONFIG)
        self.wave_index = self.group_index = 0
        self.message = "Copied original Classic waves into the draft."

    def select_wave(self, delta):
        self.wave_index = (self.wave_index + delta) % len(self.draft)
        self.group_index = 0

    def select_group(self, delta):
        self.group_index = (self.group_index + delta) % len(self.wave["groups"])

    def add_wave(self, duplicate=False):
        if len(self.draft) >= waves.MAX_WAVES:
            raise ValueError("Maximum wave count reached.")
        new = deepcopy(self.wave) if duplicate else waves.new_wave()
        self.draft.insert(self.wave_index + 1, new)
        self.wave_index += 1
        self.group_index = 0

    def remove_wave(self):
        if len(self.draft) == 1:
            raise ValueError("Keep at least one wave, or choose Default waves.")
        del self.draft[self.wave_index]
        self.wave_index = min(self.wave_index, len(self.draft) - 1)
        self.group_index = 0

    def add_group(self):
        if len(self.wave["groups"]) >= waves.MAX_GROUPS:
            raise ValueError("Maximum group count reached.")
        if waves.count_enemies(self.wave) >= waves.MAX_ENEMIES:
            raise ValueError("Maximum enemies per wave reached.")
        self.wave["groups"].insert(self.group_index + 1, {"enemy": "grunt", "count": 1})
        self.group_index += 1

    def remove_group(self):
        if len(self.wave["groups"]) == 1:
            raise ValueError("Keep at least one group per wave.")
        del self.wave["groups"][self.group_index]
        self.group_index = min(self.group_index, len(self.wave["groups"]) - 1)

    def move_group(self, delta):
        target = self.group_index + delta
        groups = self.wave["groups"]
        if 0 <= target < len(groups):
            groups[self.group_index], groups[target] = groups[target], groups[self.group_index]
            self.group_index = target

    def change_kind(self, delta):
        index = waves.ENEMY_TYPES.index(self.group["enemy"])
        self.group["enemy"] = waves.ENEMY_TYPES[(index + delta) % len(waves.ENEMY_TYPES)]

    def change_count(self, delta):
        others = waves.count_enemies(self.wave) - self.group["count"]
        self.group["count"] = max(1, min(waves.MAX_ENEMIES - others, self.group["count"] + delta))

    def change_interval(self, delta):
        value = round(self.wave["interval"] + delta, 2)
        self.wave["interval"] = max(waves.MIN_INTERVAL, min(waves.MAX_INTERVAL, value))

    def import_file(self):
        folder = self.editor.directory.parent / "wave_imports"
        folder.mkdir(parents=True, exist_ok=True)
        self.draft = waves.read(folder / "waves.json")
        self.wave_index = self.group_index = 0
        self.message = "Imported waves.json. Apply to keep the draft."

    def export_file(self):
        path = waves.export(self.editor.directory.parent / "wave_exports", self.draft)
        self.message = f"Exported to wave_exports/{path.name[:20]}..."

    def buttons(self):
        def button(x, y, width, label, action):
            return pygame.Rect(x, y, width, 40), label, action

        items = [
            button(1050, 20, 210, "Apply and return", lambda: self.close(True)),
            button(1050, 70, 210, "Cancel", self.close),
            button(1050, 145, 210, "Default waves", self.default),
            button(1050, 195, 210, "Copy original waves", self.use_original),
            button(1050, 245, 210, "Import waves.json", self.import_file),
        ]
        if self.draft is None:
            return items + [button(40, 125, 230, "New custom waves", self.custom)]
        items.extend(
            [
                button(40, 95, 130, "Previous wave", lambda: self.select_wave(-1)),
                button(180, 95, 130, "Next wave", lambda: self.select_wave(1)),
                button(340, 95, 130, "Add wave", self.add_wave),
                button(480, 95, 150, "Duplicate wave", lambda: self.add_wave(True)),
                button(640, 95, 150, "Remove wave", self.remove_wave),
                button(40, 155, 100, "-0.1 s", lambda: self.change_interval(-0.1)),
                button(150, 155, 100, "+0.1 s", lambda: self.change_interval(0.1)),
                button(540, 245, 110, "Previous", lambda: self.select_group(-1)),
                button(660, 245, 110, "Next", lambda: self.select_group(1)),
                button(540, 305, 110, "Type -", lambda: self.change_kind(-1)),
                button(660, 305, 110, "Type +", lambda: self.change_kind(1)),
                button(540, 365, 70, "-5", lambda: self.change_count(-5)),
                button(620, 365, 70, "-1", lambda: self.change_count(-1)),
                button(700, 365, 70, "+1", lambda: self.change_count(1)),
                button(780, 365, 70, "+5", lambda: self.change_count(5)),
                button(540, 425, 140, "Add group", self.add_group),
                button(690, 425, 140, "Remove group", self.remove_group),
                button(540, 485, 140, "Move up", lambda: self.move_group(-1)),
                button(690, 485, 140, "Move down", lambda: self.move_group(1)),
                button(1050, 295, 210, "Export waves", self.export_file),
            ]
        )
        return items

    def handle(self, event):
        if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
            self.close()
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            for rect, _, action in self.buttons():
                if rect.collidepoint(event.pos):
                    try:
                        action()
                    except (ValueError, OSError) as error:
                        self.message = str(error)
                    return
            if self.draft is not None:
                x, y = event.pos
                if 40 <= x < 510 and 258 <= y < 258 + 27 * len(self.wave["groups"]):
                    self.group_index = (y - 258) // 27

    def draw(self):
        g = self.editor.game
        g.screen.fill(settings.BACKGROUND_COLOR)
        g.draw_text("Custom Wave Editor", (40, 25))
        g.draw_text("Classic custom maps only | Endless uses generated waves", (40, 57), small=True)
        if self.draft is None:
            g.draw_text("Using original Classic waves.", (40, 210))
            g.draw_text("Create a sequence or copy the original waves.", (40, 243), small=True)
        else:
            count = waves.count_enemies(self.wave)
            total = sum(waves.count_enemies(wave) for wave in self.draft)
            interval = self.wave["interval"]
            window = max(0, count - 1) * interval
            g.draw_text(
                f"Wave {self.wave_index + 1}/{len(self.draft)} | {total} total enemies", (40, 203)
            )
            g.draw_text(
                f"Interval: {interval:.2f}s | {count} enemies | Spawn span: {window:.1f}s",
                (270, 165),
                small=True,
            )
            for i, group in enumerate(self.wave["groups"]):
                rect = pygame.Rect(40, 258 + i * 27, 470, 26)
                color = (57, 100, 85) if i == self.group_index else (45, 53, 61)
                pygame.draw.rect(g.screen, color, rect, border_radius=4)
                label = f"{i + 1}. {group['enemy'].title()} x {group['count']}"
                g.draw_text(label, (rect.x + 10, rect.y + 4), small=True)
            g.draw_text(f"Group {self.group_index + 1}: {self.group['enemy'].title()}", (540, 218))
            hint = {
                "bulwark": "Heavy-hit resistance: halves damage above 35 after armor.",
                "specter": "Evades every third hit; slowing still applies.",
                "aegis": "Boss: gains shields at 65% and 30% HP.",
                "tempest": "Boss: faster at 65% and 30% HP; resists slows.",
            }.get(self.group["enemy"])
            if hint:
                g.draw_text(hint, (40, 632), small=True)
            g.draw_text(
                "Preview is before difficulty scaling; not a balance rating.", (40, 605), small=True
            )
        for rect, label, _ in self.buttons():
            g.draw_button(rect, label)
        g.draw_text(self.message[:110], (40, 665), small=True)
