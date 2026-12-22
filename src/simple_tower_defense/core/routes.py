"""Validate optional additional routes without changing legacy map identifiers."""

import json
from pathlib import Path

MAX_ROUTES = 4


def expand_route(path, columns, rows):
    """Return every tile of a simple, orthogonal left-to-right route."""
    if not isinstance(path, list) or not 2 <= len(path) <= columns * rows:
        raise ValueError("Each route needs two or more waypoints.")
    for point in path:
        if (
            not isinstance(point, list)
            or len(point) != 2
            or any(not isinstance(v, int) or isinstance(v, bool) for v in point)
            or not 0 <= point[0] < columns
            or not 0 <= point[1] < rows
        ):
            raise ValueError("Route waypoint outside battlefield.")
    if path[0][0] != 0 or path[-1][0] != columns - 1:
        raise ValueError("Each route must start on the left and exit on the right.")
    visited = {tuple(path[0])}
    for (x, y), (a, b) in zip(path, path[1:], strict=False):
        if (x == a) == (y == b):
            raise ValueError("Route segments must be straight and nonzero.")
        dx, dy = (a > x) - (a < x), (b > y) - (b < y)
        while (x, y) != (a, b):
            x, y = x + dx, y + dy
            if (x, y) in visited:
                raise ValueError("A route cannot cross or retrace itself.")
            visited.add((x, y))
    return visited


def validate_additional(primary, additional, columns, rows):
    """Validate up to three extra tile-disjoint routes."""
    if not isinstance(additional, list) or len(additional) >= MAX_ROUTES:
        raise ValueError("Use one to four routes.")
    if not additional:
        return []
    occupied = expand_route(primary, columns, rows)
    results = []
    for path in additional:
        tiles = expand_route(path, columns, rows)
        if occupied & tiles:
            raise ValueError("Different routes cannot share or cross tiles.")
        occupied.update(tiles)
        results.append([list(point) for point in path])
    return results


def attach_routes(board, map_path):
    """Extend an already loaded GameMap; keep its primary path API unchanged."""
    data = json.loads(Path(map_path).read_text(encoding="utf-8-sig"))
    additional = validate_additional(
        data["path"], data.get("additional_paths", []), board.columns, board.rows
    )
    route_tiles = [set(board.path_tiles)]
    route_tiles.extend(expand_route(path, board.columns, board.rows) for path in additional)
    board.routes = [board.path, *additional]
    board.spawn_tiles = {tuple(path[0]) for path in board.routes}
    board.exit_tiles = {tuple(path[-1]) for path in board.routes}
    board.tile_routes = {tile: tiles for tiles in route_tiles for tile in tiles}
    if additional:
        board.path_tiles = set().union(*route_tiles)


def pixel_routes(board):
    """Return independent waypoint sequences, preserving the legacy first route."""
    return [
        board.get_waypoints(),
        *[[board.grid_to_pixel(tuple(point)) for point in path] for path in board.routes[1:]],
    ]
