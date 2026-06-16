"""CSV room persistence compatible with the original C++ file format."""

from __future__ import annotations

import csv
from pathlib import Path

from shortest_path_finder.models import CellType, Point

_CELL_TO_INT = {
    CellType.START: 0,
    CellType.FINISH: 1,
    CellType.WALL: 2,
    CellType.FREE: 3,
    CellType.PATH: 9,
}
_INT_TO_CELL = {value: key for key, value in _CELL_TO_INT.items()}
_INT_TO_CELL[9] = CellType.PATH


def load_room(path: Path) -> list[list[CellType]]:
    """Load a semicolon-delimited room file."""

    rows: list[list[CellType]] = []
    with path.open(newline="", encoding="utf-8") as file:
        for raw_row in csv.reader(file, delimiter=";"):
            values = [value for value in raw_row if value != ""]
            if not values:
                continue
            rows.append([_INT_TO_CELL[_parse_cell(value)] for value in values])
    if not rows or len({len(row) for row in rows}) != 1:
        msg = "room file must contain a non-empty rectangular grid"
        raise ValueError(msg)
    return rows


def save_room(path: Path, room: list[list[CellType]], path_points: tuple[Point, ...] = ()) -> None:
    """Save a room, optionally overlaying path cells as value 9."""

    output = [row.copy() for row in room]
    for point in path_points[1:-1]:
        output[point.row][point.column] = CellType.PATH
    with path.open("w", newline="", encoding="utf-8") as file:
        writer = csv.writer(file, delimiter=";")
        writer.writerows([[_CELL_TO_INT[cell] for cell in row] for row in output])


def room_to_passability(room: list[list[CellType]]) -> list[list[bool]]:
    """Convert a typed room into the boolean grid used by algorithms."""

    return [[cell is not CellType.WALL for cell in row] for row in room]


def find_endpoint(room: list[list[CellType]], endpoint: CellType) -> Point:
    """Find the single start or finish cell in a room."""

    matches = [
        Point(row_index, column_index)
        for row_index, row in enumerate(room)
        for column_index, cell in enumerate(row)
        if cell is endpoint
    ]
    if len(matches) != 1:
        msg = f"expected exactly one {endpoint.value} cell, found {len(matches)}"
        raise ValueError(msg)
    return matches[0]


def _parse_cell(value: str) -> int:
    try:
        parsed = int(value)
    except ValueError as exc:
        msg = f"invalid room cell {value!r}"
        raise ValueError(msg) from exc
    if parsed not in _INT_TO_CELL:
        msg = f"unsupported room cell {parsed}"
        raise ValueError(msg)
    return parsed
