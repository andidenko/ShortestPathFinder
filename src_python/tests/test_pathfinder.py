from shortest_path_finder.models import Algorithm, Point
from shortest_path_finder.pathfinder import PathFinder


def test_shortest_algorithms_find_same_path_length() -> None:
    grid = [
        [True, True, True, True],
        [False, False, True, False],
        [True, True, True, True],
    ]
    expected_length = 6
    for algorithm in (
        Algorithm.BFS,
        Algorithm.DIJKSTRA,
        Algorithm.ASTAR_MANHATTAN,
        Algorithm.ASTAR_EUCLIDEAN,
    ):
        result = PathFinder(grid, Point(0, 0), Point(2, 3)).search(algorithm)
        assert result.reached_destination
        assert len(result.path) == expected_length
        assert result.path[0] == Point(0, 0)
        assert result.path[-1] == Point(2, 3)


def test_unreachable_returns_empty_path() -> None:
    grid = [[True, False, True]]

    result = PathFinder(grid, Point(0, 0), Point(0, 2)).breadth_first_search()

    assert not result.reached_destination
    assert result.path == ()
