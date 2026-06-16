"""Small command-line runner for room CSV files."""

from __future__ import annotations

import argparse
from pathlib import Path

from shortest_path_finder.models import Algorithm, CellType
from shortest_path_finder.pathfinder import PathFinder
from shortest_path_finder.room_io import find_endpoint, load_room, room_to_passability, save_room


def main() -> int:
    """Run a pathfinding algorithm against a CSV room file."""

    parser = argparse.ArgumentParser()
    parser.add_argument("room", type=Path)
    parser.add_argument("--output", type=Path)
    parser.add_argument(
        "--algorithm",
        choices=[algorithm.value for algorithm in Algorithm],
        default=Algorithm.BFS.value,
    )
    args = parser.parse_args()

    room = load_room(args.room)
    result = PathFinder(
        room_to_passability(room),
        find_endpoint(room, CellType.START),
        find_endpoint(room, CellType.FINISH),
    ).search(Algorithm(args.algorithm))
    if args.output:
        save_room(args.output, room, result.path)
    print(
        f"reached={result.reached_destination} "
        f"length={len(result.path)} "
        f"time={result.elapsed_seconds:.6f}s"
    )
    return 0 if result.reached_destination else 1


if __name__ == "__main__":
    raise SystemExit(main())
