"""PyQt6 user interface for the Python rewrite."""

from __future__ import annotations

from PyQt6.QtCore import QSize, Qt
from PyQt6.QtGui import QColor, QPainter
from PyQt6.QtWidgets import (
    QComboBox,
    QHBoxLayout,
    QLabel,
    QMainWindow,
    QPushButton,
    QSpinBox,
    QVBoxLayout,
    QWidget,
)

from shortest_path_finder.maze import generate_maze
from shortest_path_finder.models import Algorithm, CellType, Point
from shortest_path_finder.pathfinder import PathFinder

_COLORS = {
    CellType.START: QColor("#2ecc71"),
    CellType.FINISH: QColor("#e74c3c"),
    CellType.WALL: QColor("#2c3e50"),
    CellType.FREE: QColor("#ecf0f1"),
    CellType.PATH: QColor("#f1c40f"),
}


class GridWidget(QWidget):
    """Drawable and editable room grid."""

    def __init__(self) -> None:
        """Create a default room."""

        super().__init__()
        self.room = self._new_room(15, 21)
        self.setMinimumSize(QSize(500, 400))

    def set_room(self, room: list[list[CellType]]) -> None:
        """Replace the displayed room."""

        self.room = room
        self.update()

    def paintEvent(self, _event: object) -> None:
        """Paint the current grid."""

        painter = QPainter(self)
        rows = len(self.room)
        columns = len(self.room[0])
        cell = min(self.width() / columns, self.height() / rows)
        for row_index, row in enumerate(self.room):
            for column_index, value in enumerate(row):
                painter.fillRect(
                    int(column_index * cell),
                    int(row_index * cell),
                    int(cell),
                    int(cell),
                    _COLORS[value],
                )
                painter.setPen(QColor("#bdc3c7"))
                painter.drawRect(
                    int(column_index * cell), int(row_index * cell), int(cell), int(cell)
                )

    def mousePressEvent(self, event: object) -> None:
        """Toggle walls with left-clicks."""

        if not hasattr(event, "position"):
            return
        rows = len(self.room)
        columns = len(self.room[0])
        cell = min(self.width() / columns, self.height() / rows)
        point = event.position()
        row = int(point.y() / cell)
        column = int(point.x() / cell)
        if 0 <= row < rows and 0 <= column < columns:
            current = self.room[row][column]
            if current is CellType.FREE:
                self.room[row][column] = CellType.WALL
            elif current is CellType.WALL:
                self.room[row][column] = CellType.FREE
            self.update()

    @staticmethod
    def _new_room(rows: int, columns: int) -> list[list[CellType]]:
        room = [[CellType.FREE for _ in range(columns)] for _ in range(rows)]
        room[0][0] = CellType.START
        room[rows - 1][columns - 1] = CellType.FINISH
        return room


class MainWindow(QMainWindow):
    """Main PyQt window."""

    def __init__(self) -> None:
        """Build controls and grid widget."""

        super().__init__()
        self.setWindowTitle("Shortest Path Finder")
        self.grid = GridWidget()
        self.rows = QSpinBox(minimum=2, maximum=99, value=15)
        self.columns = QSpinBox(minimum=2, maximum=99, value=21)
        self.algorithm = QComboBox()
        self.algorithm.addItems([algorithm.value for algorithm in Algorithm])
        self.status = QLabel("Ready")

        generate_button = QPushButton("Generate maze")
        generate_button.clicked.connect(self.generate_maze)
        run_button = QPushButton("Find path")
        run_button.clicked.connect(self.find_path)
        clear_button = QPushButton("Clear")
        clear_button.clicked.connect(self.clear_room)

        controls = QHBoxLayout()
        for widget in (
            QLabel("Rows"), self.rows, QLabel("Columns"), self.columns,
            self.algorithm, generate_button, run_button, clear_button,
        ):
            controls.addWidget(widget)
        layout = QVBoxLayout()
        layout.addLayout(controls)
        layout.addWidget(self.grid)
        layout.addWidget(self.status, alignment=Qt.AlignmentFlag.AlignLeft)
        container = QWidget()
        container.setLayout(layout)
        self.setCentralWidget(container)

    def generate_maze(self) -> None:
        """Generate and display a random maze."""

        maze = generate_maze(self.rows.value(), self.columns.value())
        room = [[CellType.FREE if cell else CellType.WALL for cell in row] for row in maze]
        room[0][0] = CellType.START
        room[-1][-1] = CellType.FINISH
        self.grid.set_room(room)
        self.status.setText("Maze generated")

    def clear_room(self) -> None:
        """Reset to an empty room."""

        self.grid.set_room(GridWidget._new_room(self.rows.value(), self.columns.value()))
        self.status.setText("Room cleared")

    def find_path(self) -> None:
        """Run the selected pathfinder and draw the result."""

        room: list[list[CellType]] = [
            [CellType.FREE if cell is CellType.PATH else cell for cell in row]
            for row in self.grid.room
        ]
        start = self._find(CellType.START)
        finish = self._find(CellType.FINISH)
        grid = [[cell is not CellType.WALL for cell in row] for row in room]
        algorithm = Algorithm(self.algorithm.currentText())
        result = PathFinder(grid, start, finish).search(algorithm)
        for point in result.path[1:-1]:
            room[point.row][point.column] = CellType.PATH
        self.grid.set_room(room)
        self.status.setText(
            f"{algorithm.value}: {'found' if result.reached_destination else 'not found'} "
            f"in {result.elapsed_seconds:.6f}s, {len(result.history)} steps"
        )

    def _find(self, cell_type: CellType) -> Point:
        for row_index, row in enumerate(self.grid.room):
            for column_index, cell in enumerate(row):
                if cell is cell_type:
                    return Point(row_index, column_index)
        msg = f"missing {cell_type.value} cell"
        raise ValueError(msg)
