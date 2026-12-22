"""Cache a single static battlefield background; never cache dynamic entities."""


class TerrainCache:
    def __init__(self):
        self.board = None
        self.surface = None
        self.format = None
        self.theme = None
        self.builds = 0

    def draw(self, screen, board, draw_terrain):
        """Called immediately after the logical canvas is filled with background."""
        surface_format = screen.get_size(), screen.get_bitsize(), screen.get_masks()
        theme = getattr(board, "theme", None)
        if (
            self.board is not board
            or self.format != surface_format
            or self.theme != theme
            or self.surface is None
        ):
            # Copy the freshly cleared canvas, retaining pixel format and fallback colors.
            surface = screen.copy()
            surface.set_clip(None)
            draw_terrain(surface, board)
            self.board = board
            self.surface = surface
            self.format = surface_format
            self.theme = theme
            self.builds += 1
        screen.blit(self.surface, (0, 0))

    def clear(self):
        self.board = self.surface = self.format = self.theme = None
