"""In-game waypoint editor and custom map library."""

import pygame

from simple_tower_defense import settings
from simple_tower_defense.core import custom_maps, statistics, themes
from simple_tower_defense.ui.wave_editor import WaveEditor


class Editor:
    def __init__(self, game):
        self.game = game
        self.wave_editor = WaveEditor(self)
        self.directory = game.store.directory / "custom_maps"
        self.name = "New battlefield"
        self.theme = themes.DEFAULT
        self.gold = 250
        self.lives = 20
        self.routes = [[]]
        self.active_route = 0
        self.message = "Click waypoints from left to right. Right click to undo."
        self.naming = False
        self.index = -1
        self.difficulty = "Normal"

    @property
    def path(self):
        return self.routes[self.active_route]

    @path.setter
    def path(self, value):
        self.routes[self.active_route] = value

    def add_route(self):
        if len(self.routes) >= 4:
            self.message = "Maximum of four routes."
            return
        self.routes.append([])
        self.active_route = len(self.routes) - 1
        self.message = "New route. Start on the left edge."

    def next_route(self):
        self.active_route = (self.active_route + 1) % len(self.routes)
        self.message = "Editing route " + str(self.active_route + 1)

    def remove_route(self):
        if len(self.routes) == 1:
            self.path.clear()
        else:
            del self.routes[self.active_route]
            self.active_route = min(self.active_route, len(self.routes) - 1)
        self.message = "Route removed."

    def data(self):
        data = {
            "name": self.name,
            "columns": 26,
            "rows": 16,
            "tile_size": 40,
            "starting_gold": self.gold,
            "starting_lives": self.lives,
            "path": self.routes[0],
        }
        if self.theme.id != themes.DEFAULT_ID:
            data["theme"] = self.theme.id
        if len(self.routes) > 1:
            data["additional_paths"] = self.routes[1:]
        if self.wave_editor.saved is not None:
            data["waves"] = self.wave_editor.saved
        return data

    def save(self):
        path = custom_maps.save_map(self.directory, self.data())
        self.message = "Saved: " + self.name
        self.achievement_notice()
        return path

    def load(self):
        maps = custom_maps.library(self.directory)
        if not maps:
            self.message = "No saved maps. Create or import one first."
            return
        self.index = (self.index + 1) % len(maps)
        data = custom_maps.read_map(maps[self.index])
        self.wave_editor.load(data.get("waves"))
        self.name = data["name"]
        self.theme = themes.for_map(data)
        self.routes = [data["path"], *data.get("additional_paths", [])]
        self.active_route = 0
        self.gold, self.lives = data["starting_gold"], data["starting_lives"]
        self.message = f"Loaded {self.index + 1}/{len(maps)}: {self.name} ({self.theme.label})"

    def import_maps(self):
        inbox = self.directory.parent / "map_imports"
        inbox.mkdir(parents=True, exist_ok=True)
        good = bad = 0
        for path in sorted(inbox.glob("*.json")):
            try:
                custom_maps.save_map(self.directory, custom_maps.read_map(path))
                good += 1
            except (OSError, ValueError):
                bad += 1
        self.message = f"Imported {good}; rejected {bad}. Use Next saved map."
        self.achievement_notice()

    def achievement_notice(self):
        try:
            earned = statistics.refresh(self.game.store, len(custom_maps.library(self.directory)))
        except (OSError, ValueError) as error:
            self.message = str(error)
            return
        if earned:
            self.message += " | Unlocked: " + statistics.titles(earned)

    def play(self, mode):
        path = self.save()
        self.game.new_run(path, self.difficulty, mode)

    def cycle_difficulty(self):
        modes = ("Easy", "Normal", "Hard", "Expert")
        self.difficulty = modes[(modes.index(self.difficulty) + 1) % len(modes)]

    def buttons(self):
        from simple_tower_defense.ui.menu import Screen

        actions = [
            ("Rename", self.begin_name),
            (f"Gold: {self.gold}", self.cycle_gold),
            (f"Lives: {self.lives}", self.cycle_lives),
            ("Undo waypoint", self.undo),
            ("Clear route", self.path.clear),
            ("Save map", self.save),
            ("Next saved map", self.load),
            ("Import JSON files", self.import_maps),
            (f"Difficulty: {self.difficulty}", self.cycle_difficulty),
            ("Play Classic", lambda: self.play("Classic")),
            ("Play Endless", lambda: self.play("Endless")),
            ("Main menu", lambda: self.game.menu.go(Screen.MAIN)),
        ]
        return [
            (pygame.Rect(1050, 85 + i * 51, 220, 43), label, action)
            for i, (label, action) in enumerate(actions)
        ]

    def begin_name(self):
        self.naming = True
        self.name = ""
        pygame.key.start_text_input()

    def cycle_gold(self):
        self.gold = self.gold + 50 if self.gold < 10000 else 50
        self.gold = min(self.gold, 10000)

    def cycle_lives(self):
        self.lives = self.lives + 1 if self.lives < 100 else 2

    def undo(self):
        if self.path:
            self.path.pop()

    def handle(self, event):
        if self.wave_editor.open:
            self.wave_editor.handle(event)
            return
        from simple_tower_defense.ui.menu import Screen

        if self.naming:
            if event.type == pygame.TEXTINPUT:
                self.name = (self.name + event.text)[:32]
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_BACKSPACE:
                    self.name = self.name[:-1]
                elif event.key in (pygame.K_RETURN, pygame.K_ESCAPE):
                    self.naming = False
                    pygame.key.stop_text_input()
                    self.name = self.name.strip() or "New battlefield"
            return
        if event.type == pygame.KEYDOWN and event.key == pygame.K_w:
            self.wave_editor.begin()
            return
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if pygame.Rect(1050, 10, 220, 43).collidepoint(event.pos):
                self.wave_editor.begin()
                return
        if event.type == pygame.KEYDOWN:
            actions = {
                pygame.K_n: self.add_route,
                pygame.K_TAB: self.next_route,
                pygame.K_DELETE: self.remove_route,
            }
            if event.key in actions:
                actions[event.key]()
                return
        if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
            self.game.menu.go(Screen.MAIN)
        elif event.type == pygame.MOUSEBUTTONDOWN:
            if event.button == 3:
                self.undo()
            elif event.button == 1:
                x, y = event.pos
                if 0 <= x < 1040 and 80 <= y < 720:
                    point = [x // 40, (y - 80) // 40]
                    if self.path and (
                        (point[0] == self.path[-1][0]) == (point[1] == self.path[-1][1])
                    ):
                        self.message = "Choose a different tile in the same row or column."
                    elif not self.path and point[0] != 0:
                        self.message = "First waypoint must be on the left edge."
                    else:
                        self.path.append(point)
                else:
                    for rect, _, action in self.buttons():
                        if rect.collidepoint(event.pos):
                            try:
                                action()
                            except (OSError, ValueError) as error:
                                self.message = str(error)
                            break

    def draw(self):
        if self.wave_editor.open:
            self.wave_editor.draw()
            return
        g = self.game
        screen = g.screen
        screen.fill(settings.BACKGROUND_COLOR)
        pygame.draw.rect(screen, self.theme.ground, (0, 80, 1040, 640))
        for i, route in enumerate(self.routes):
            if i == self.active_route:
                continue
            other = [(x * 40 + 20, y * 40 + 100) for x, y in route]
            if len(other) > 1:
                pygame.draw.lines(screen, (100, 117, 128), False, other, 36)
            for point in other:
                pygame.draw.circle(screen, (155, 175, 183), point, 6)
        centers = [(x * 40 + 20, y * 40 + 100) for x, y in self.path]
        if len(centers) > 1:
            pygame.draw.lines(screen, self.theme.road, False, centers, 36)
        for x in range(0, 1041, 40):
            pygame.draw.line(screen, self.theme.grid, (x, 80), (x, 720))
        for y in range(80, 721, 40):
            pygame.draw.line(screen, self.theme.grid, (0, y), (1040, y))
        for i, center in enumerate(centers):
            color = settings.SPAWN_COLOR if i == 0 else settings.GOLD_COLOR
            if i == len(centers) - 1 and self.path[i][0] == 25:
                color = settings.EXIT_COLOR
            pygame.draw.circle(screen, color, center, 9)
        title = f"Map editor: {self.name}" + ("_" if self.naming else "")
        route = f"Route {self.active_route + 1}/{len(self.routes)}"
        g.draw_text(f"{title} | {route} | N add / Tab switch / Del remove", (12, 10))
        g.draw_text(self.message[:110], (12, 45), small=True)
        for rect, label, _ in self.buttons():
            g.draw_button(rect, label)
        label = "W: Wave editor"
        if self.wave_editor.saved is not None:
            label = f"Waves: {len(self.wave_editor.saved)} (W)"
        g.draw_button(pygame.Rect(1050, 10, 220, 43), label)
