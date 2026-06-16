# ShortestPathFinder Python

This directory contains a Python rewrite of the original Qt/C++ ShortestPathFinder project. It keeps the grid-based algorithms and entities, while replacing the desktop interface with a typed PyQt6 application and modern Python packaging.

## Features

- Breadth-first search
- Depth-first search and full DFS relaxation
- Dijkstra search with uniform edge costs
- A* with Manhattan or Euclidean heuristics
- Random maze generation
- CSV room loading/saving compatible with the original semicolon-delimited format
- PyQt6 GUI for editing walls, generating mazes, and drawing the discovered path

## Requirements

- Python 3.12+
- [uv](https://docs.astral.sh/uv/) for dependency management

## Install and run

```bash
cd src_python
uv sync --all-groups
uv run shortest-path-finder
```

You can also run a CSV room file from the command line:

```bash
uv run spf-cli path/to/room.csv --algorithm "a* manhattan" --output solved.csv
```

## Development checks

```bash
uv run ruff check .
uv run mypy src tests
uv run pytest
```

## Room CSV format

Cells are separated by semicolons:

- `0` — start
- `1` — finish
- `2` — wall
- `3` — free space
- `9` — saved path overlay
