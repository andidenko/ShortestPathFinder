"""Core typed entities used by the pathfinding algorithms and UI."""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import StrEnum
from math import inf


class CellType(StrEnum):
    """Supported room cell types."""

    START = "start"
    FINISH = "finish"
    WALL = "wall"
    FREE = "free"
    PATH = "path"


class Algorithm(StrEnum):
    """Pathfinding algorithms ported from the C++ application."""

    BFS = "breadth-first search"
    DFS = "depth-first search"
    DFS_FULL = "full depth-first search"
    DIJKSTRA = "dijkstra"
    ASTAR_MANHATTAN = "a* manhattan"
    ASTAR_EUCLIDEAN = "a* euclidean"


@dataclass(frozen=True, slots=True, order=True)
class Point:
    """Grid coordinate.

    Attributes:
        row: Zero-based row index.
        column: Zero-based column index.
    """

    row: int
    column: int


@dataclass(frozen=True, slots=True)
class SignalPoint:
    """Algorithm visualization event.

    Attributes:
        point: Cell whose state changed.
        visited: Whether the cell became visited; false means queued for consideration.
    """

    point: Point
    visited: bool


@dataclass(slots=True)
class Vertex:
    """Mutable algorithm state for one room cell."""

    point: Point
    passable: bool
    visited: bool = False
    queued: bool = False
    distance: float = inf
    previous: Point | None = None


@dataclass(frozen=True, slots=True)
class SearchResult:
    """Result returned by a pathfinding run.

    Attributes:
        path: Path from start to finish, empty when unreachable.
        history: Ordered visualization events.
        elapsed_seconds: Wall-clock runtime in seconds.
    """

    path: tuple[Point, ...] = ()
    history: tuple[SignalPoint, ...] = field(default_factory=tuple)
    elapsed_seconds: float = 0.0

    @property
    def reached_destination(self) -> bool:
        """Return true when a path was found."""

        return bool(self.path)
