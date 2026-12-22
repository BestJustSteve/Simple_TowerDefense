"""Resolution-independent presentation of the existing logical battlefield."""

import pygame

from simple_tower_defense import settings

LOGICAL_SIZE = (settings.SCREEN_WIDTH, settings.SCREEN_HEIGHT)
PRESETS = ((960, 540), (1280, 720), (1600, 900), (1920, 1080))
MOUSE_EVENTS = (pygame.MOUSEBUTTONDOWN, pygame.MOUSEBUTTONUP, pygame.MOUSEMOTION)


def fit_viewport(outer, logical=LOGICAL_SIZE):
    """Return the largest centered rectangle with the logical aspect ratio."""
    width, height = outer
    base_width, base_height = logical
    if min(width, height, base_width, base_height) <= 0:
        raise ValueError("Display dimensions must be positive.")
    if width * base_height <= height * base_width:
        view_width = width
        view_height = max(1, width * base_height // base_width)
    else:
        view_width = max(1, height * base_width // base_height)
        view_height = height
    return pygame.Rect(
        (width - view_width) // 2, (height - view_height) // 2, view_width, view_height
    )


def logical_position(position, viewport, logical=LOGICAL_SIZE):
    """Map a display-surface coordinate to the game canvas or return None."""
    if not viewport.collidepoint(position):
        return None
    return (
        (position[0] - viewport.x) * logical[0] // viewport.width,
        (position[1] - viewport.y) * logical[1] // viewport.height,
    )


def parse_preferences(data):
    """Read optional schema-1 display fields; ignore invalid or legacy values."""
    default = LOGICAL_SIZE, False
    if not isinstance(data, dict):
        return default
    display = data.get("display")
    if not isinstance(display, dict):
        return default
    size = display.get("window_size")
    valid = (
        isinstance(size, (list, tuple))
        and len(size) == 2
        and all(isinstance(value, int) and not isinstance(value, bool) for value in size)
        and 320 <= size[0] <= 7680
        and 180 <= size[1] <= 4320
    )
    fullscreen = display.get("fullscreen")
    return (tuple(size) if valid else LOGICAL_SIZE, fullscreen is True)


class Display:
    """Own the physical window and an unchanged gameplay drawing surface."""

    def __init__(self):
        self.canvas = pygame.Surface(LOGICAL_SIZE)
        self.fullscreen = False
        self.window_size = self.fit_window(LOGICAL_SIZE)
        self.last_error = ""
        self.scaled = None
        pygame.display.set_mode(self.window_size, pygame.RESIZABLE)
        self.window_size = pygame.display.get_window_size()

    @staticmethod
    def fit_window(size):
        """Fit requested window dimensions within the primary desktop."""
        if pygame.display.get_driver() == "dummy":
            return tuple(size)
        desktop_width, desktop_height = pygame.display.get_desktop_sizes()[0]
        limit = (max(1, desktop_width - 40), max(1, desktop_height - 100))
        if size[0] <= limit[0] and size[1] <= limit[1]:
            return tuple(size)
        return fit_viewport(limit, size).size

    def configure(self, size, fullscreen):
        """Change modes, recovering the previous mode if SDL rejects a request."""
        previous_mode = self.fullscreen
        previous_size = self.window_size if previous_mode else pygame.display.get_window_size()
        size = self.fit_window(size)
        if fullscreen == previous_mode and size == previous_size:
            return True
        try:
            pygame.display.set_mode(
                (0, 0) if fullscreen else size,
                pygame.FULLSCREEN if fullscreen else pygame.RESIZABLE,
            )
        except pygame.error as error:
            self.last_error = f"Display change failed: {error}"
            pygame.display.set_mode(
                (0, 0) if previous_mode else previous_size,
                pygame.FULLSCREEN if previous_mode else pygame.RESIZABLE,
            )
            return False
        self.fullscreen = fullscreen
        self.window_size = size if fullscreen else pygame.display.get_window_size()
        self.scaled = None
        self.last_error = ""
        return True

    def restore(self, data):
        size, fullscreen = parse_preferences(data)
        # Headless smoke tests should never request a real fullscreen mode.
        if pygame.display.get_driver() == "dummy":
            fullscreen = False
        return self.configure(size, fullscreen)

    def preferences(self):
        size = self.window_size if self.fullscreen else pygame.display.get_window_size()
        if not (320 <= size[0] <= 7680 and 180 <= size[1] <= 4320):
            size = LOGICAL_SIZE
        return {"window_size": list(size), "fullscreen": self.fullscreen}

    def toggle_fullscreen(self):
        if not self.fullscreen:
            self.window_size = pygame.display.get_window_size()
        return self.configure(self.window_size, not self.fullscreen)

    def cycle_resolution(self):
        """Cycle desktop-fitting presets; selecting one returns to windowed mode."""
        sizes = list(dict.fromkeys(self.fit_window(size) for size in PRESETS))
        current = self.window_size if self.fullscreen else pygame.display.get_window_size()
        index = sizes.index(current) + 1 if current in sizes else 0
        return self.configure(sizes[index % len(sizes)], False)

    @property
    def mode_label(self):
        return "Fullscreen" if self.fullscreen else "Windowed"

    @property
    def resolution_label(self):
        width, height = pygame.display.get_window_size()
        prefix = "Change failed: " if self.last_error else ""
        return f"{prefix}{width} x {height}"

    def handle_event(self, event):
        """Consume display controls before any screen-specific event dispatch."""
        if event.type == pygame.VIDEORESIZE:
            # Pygame 2 automatically resizes the display surface.
            if not self.fullscreen:
                size = pygame.display.get_window_size()
                if min(size) > 0:
                    self.window_size = size
            self.scaled = None
            return True
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_F11:
                self.toggle_fullscreen()
                return True
            if event.key == pygame.K_F10:
                self.cycle_resolution()
                return True
        return False

    def map_position(self, position):
        """Convert window-relative input, including possible high-DPI scaling."""
        surface = pygame.display.get_surface()
        window_width, window_height = pygame.display.get_window_size()
        if surface is None or min(window_width, window_height) <= 0:
            return None
        width, height = surface.get_size()
        if min(width, height) <= 0:
            return None
        pixel = position[0] * width // window_width, position[1] * height // window_height
        return logical_position(pixel, fit_viewport((width, height)))

    def mouse_position(self):
        position = self.map_position(pygame.mouse.get_pos())
        return (-1, -1) if position is None else position

    def map_event(self, event):
        """Translate mouse events once, preserving other event attributes."""
        if event.type not in MOUSE_EVENTS:
            return event
        position = self.map_position(event.pos)
        if position is None:
            return None
        return pygame.event.Event(event.type, {**event.dict, "pos": position})

    def present(self):
        """Scale the logical canvas into a centered, black-letterboxed viewport."""
        surface = pygame.display.get_surface()
        if surface is None or min(surface.get_size()) <= 0:
            return
        viewport = fit_viewport(surface.get_size())
        surface.fill((0, 0, 0))
        if viewport.size == LOGICAL_SIZE:
            surface.blit(self.canvas, viewport)
        else:
            if self.scaled is None or self.scaled.get_size() != viewport.size:
                self.scaled = pygame.Surface(viewport.size, depth=self.canvas.get_bitsize())
            pygame.transform.smoothscale(self.canvas, viewport.size, self.scaled)
            surface.blit(self.scaled, viewport)
        pygame.display.flip()
