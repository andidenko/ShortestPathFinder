"""Application entry point."""

from __future__ import annotations

import sys
from typing import cast

from PyQt6.QtWidgets import QApplication

from shortest_path_finder.gui import MainWindow


def main() -> int:
    """Run the PyQt application."""

    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()
    return cast("int", app.exec())


if __name__ == "__main__":
    raise SystemExit(main())
