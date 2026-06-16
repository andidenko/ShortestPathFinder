"""Grid pathfinding algorithms extracted from the C++ implementation."""

from __future__ import annotations

from collections import deque
from collections.abc import Callable, Iterable, Sequence
from heapq import heappop, heappush
from math import hypot
from time import perf_counter

from shortest_path_finder.models import Algorithm, Point, SearchResult, SignalPoint, Vertex

Grid = Sequence[Sequence[bool]]
Heuristic = Callable[[Point], float]


class PathFinder:
    """Find paths over a rectangular passability grid.

    The port preserves the original four-neighbour movement order: up, left,
    down, right. A true grid value means that the cell is passable.
    """

    def __init__(self, grid: Grid, start: Point, finish: Point) -> None:
        """Initialize the finder.

        Args:
            grid: Rectangular grid where true cells are traversable.
            start: Starting coordinate.
            finish: Destination coordinate.

        Raises:
            ValueError: If the grid is empty, jagged, or endpoints are invalid.
        """

        self._validate_grid(grid)
        self._rows = len(grid)
        self._columns = len(grid[0])
        self._start = start
        self._finish = finish
        self._validate_point(start, "start")
        self._validate_point(finish, "finish")
        if not grid[start.row][start.column] or not grid[finish.row][finish.column]:
            msg = "start and finish cells must be passable"
            raise ValueError(msg)
        self._vertices = [
            [Vertex(Point(row, column), bool(grid[row][column])) for column in range(self._columns)]
            for row in range(self._rows)
        ]

    def search(self, algorithm: Algorithm) -> SearchResult:
        """Run the selected algorithm."""

        match algorithm:
            case Algorithm.BFS:
                return self.breadth_first_search()
            case Algorithm.DFS:
                return self.depth_first_search(stop_at_finish=True)
            case Algorithm.DFS_FULL:
                return self.depth_first_search(stop_at_finish=False)
            case Algorithm.DIJKSTRA:
                return self.dijkstra_search()
            case Algorithm.ASTAR_MANHATTAN:
                return self.a_star_search(self._manhattan)
            case Algorithm.ASTAR_EUCLIDEAN:
                return self.a_star_search(self._euclidean)

    def breadth_first_search(self) -> SearchResult:
        """Run breadth-first search."""

        start_time = perf_counter()
        history: list[SignalPoint] = []
        queue: deque[Vertex] = deque([self._starting_vertex()])
        self._starting_vertex().distance = 0
        self._starting_vertex().queued = True

        while queue and not self._finishing_vertex().visited:
            current = queue.popleft()
            self._visit(current, history)
            for neighbour in self._neighbours(current.point):
                if self._can_enqueue_once(neighbour):
                    self._enqueue(neighbour, current, history)
                    queue.append(neighbour)

        return self._result(history, start_time)

    def depth_first_search(self, *, stop_at_finish: bool) -> SearchResult:
        """Run either early-stopping or full DFS relaxation."""

        start_time = perf_counter()
        history: list[SignalPoint] = []
        stack = [self._starting_vertex()]
        self._starting_vertex().distance = 0
        self._starting_vertex().queued = True

        while stack and (not stop_at_finish or not self._finishing_vertex().visited):
            current = stack.pop()
            self._visit(current, history)
            for neighbour in self._neighbours(current.point):
                better_path = neighbour.distance > current.distance + 1
                if stop_at_finish:
                    if self._can_enqueue_once(neighbour):
                        self._enqueue(neighbour, current, history)
                        stack.append(neighbour)
                elif neighbour.passable and better_path:
                    self._enqueue(neighbour, current, history)
                    if not neighbour.queued:
                        neighbour.queued = True
                        stack.append(neighbour)

        return self._result(history, start_time)

    def dijkstra_search(self) -> SearchResult:
        """Run Dijkstra search with uniform edge costs."""

        return self._priority_search(lambda _point: 0.0)

    def a_star_search(self, heuristic: Heuristic) -> SearchResult:
        """Run A* with the supplied heuristic."""

        return self._priority_search(heuristic)

    def _priority_search(self, heuristic: Heuristic) -> SearchResult:
        start_time = perf_counter()
        history: list[SignalPoint] = []
        counter = 0
        start = self._starting_vertex()
        start.distance = 0
        start.queued = True
        heap: list[tuple[float, int, Vertex]] = [(heuristic(start.point), counter, start)]

        while heap and not self._finishing_vertex().visited:
            _, _, current = heappop(heap)
            if current.visited:
                continue
            self._visit(current, history)
            for neighbour in self._neighbours(current.point):
                if self._can_relax_priority(neighbour, current):
                    self._enqueue(neighbour, current, history)
                    counter += 1
                    priority = neighbour.distance + heuristic(neighbour.point)
                    heappush(heap, (priority, counter, neighbour))

        return self._result(history, start_time)

    def _neighbours(self, point: Point) -> Iterable[Vertex]:
        candidates = (
            Point(point.row - 1, point.column),
            Point(point.row, point.column - 1),
            Point(point.row + 1, point.column),
            Point(point.row, point.column + 1),
        )
        for candidate in candidates:
            if 0 <= candidate.row < self._rows and 0 <= candidate.column < self._columns:
                yield self._vertices[candidate.row][candidate.column]

    def _visit(self, vertex: Vertex, history: list[SignalPoint]) -> None:
        vertex.queued = False
        vertex.visited = True
        history.append(SignalPoint(vertex.point, visited=True))

    def _enqueue(self, neighbour: Vertex, current: Vertex, history: list[SignalPoint]) -> None:
        neighbour.distance = current.distance + 1
        neighbour.previous = current.point
        neighbour.queued = True
        history.append(SignalPoint(neighbour.point, visited=False))

    def _can_enqueue_once(self, vertex: Vertex) -> bool:
        return vertex.passable and not vertex.visited and not vertex.queued

    def _can_relax_priority(self, neighbour: Vertex, current: Vertex) -> bool:
        return (
            neighbour.passable
            and not neighbour.visited
            and current.distance + 1 < neighbour.distance
        )

    def _build_path(self) -> tuple[Point, ...]:
        if not self._finishing_vertex().visited:
            return ()
        path = [self._finish]
        current = self._finishing_vertex()
        while current.point != self._start:
            if current.previous is None:
                return ()
            path.append(current.previous)
            current = self._vertices[current.previous.row][current.previous.column]
        path.reverse()
        return tuple(path)

    def _result(self, history: list[SignalPoint], start_time: float) -> SearchResult:
        return SearchResult(
            path=self._build_path(),
            history=tuple(history),
            elapsed_seconds=perf_counter() - start_time,
        )

    def _starting_vertex(self) -> Vertex:
        return self._vertices[self._start.row][self._start.column]

    def _finishing_vertex(self) -> Vertex:
        return self._vertices[self._finish.row][self._finish.column]

    def _manhattan(self, point: Point) -> float:
        return abs(point.row - self._finish.row) + abs(point.column - self._finish.column)

    def _euclidean(self, point: Point) -> float:
        return hypot(point.row - self._finish.row, point.column - self._finish.column)

    def _validate_point(self, point: Point, label: str) -> None:
        if not (0 <= point.row < self._rows and 0 <= point.column < self._columns):
            msg = f"{label} point {point!r} is outside the grid"
            raise ValueError(msg)

    @staticmethod
    def _validate_grid(grid: Grid) -> None:
        if not grid or not grid[0]:
            msg = "grid must not be empty"
            raise ValueError(msg)
        width = len(grid[0])
        if any(len(row) != width for row in grid):
            msg = "grid must be rectangular"
            raise ValueError(msg)
