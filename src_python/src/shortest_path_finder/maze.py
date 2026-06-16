"""Maze generation ported from the C++ recursive-backtracker implementation."""

from __future__ import annotations

from random import Random

from shortest_path_finder.models import Point


def generate_maze(rows: int, columns: int, *, seed: int | None = None) -> list[list[bool]]:
    """Generate a perfect maze on odd/even lattice cells.

    Args:
        rows: Number of grid rows.
        columns: Number of grid columns.
        seed: Optional deterministic random seed.

    Returns:
        A grid where true cells are passages and false cells are walls.
    """

    if rows <= 0 or columns <= 0:
        msg = "maze dimensions must be positive"
        raise ValueError(msg)
    rng = Random(seed)
    maze = [[False for _ in range(columns)] for _ in range(rows)]
    for row in range(0, rows, 2):
        for column in range(0, columns, 2):
            maze[row][column] = True

    visited = [[False for _ in range(columns)] for _ in range(rows)]
    stack = [Point(rng.randrange((rows + 1) // 2) * 2, rng.randrange((columns + 1) // 2) * 2)]
    while stack:
        current = stack[-1]
        visited[current.row][current.column] = True
        neighbours = [
            point
            for point in (
                Point(current.row - 2, current.column),
                Point(current.row, current.column - 2),
                Point(current.row + 2, current.column),
                Point(current.row, current.column + 2),
            )
            if 0 <= point.row < rows
            and 0 <= point.column < columns
            and not visited[point.row][point.column]
        ]
        if not neighbours:
            stack.pop()
            continue
        selected = rng.choice(neighbours)
        maze[(current.row + selected.row) // 2][(current.column + selected.column) // 2] = True
        stack.append(selected)
    return maze
