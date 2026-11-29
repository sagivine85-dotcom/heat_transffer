import sys
from pathlib import Path

from PySide6.QtCore import Qt, QTimer # pylint: disable=no-name-in-module
from PySide6.QtWidgets import QApplication, QSpinBox, QComboBox, QFrame, QHBoxLayout, QLabel, QPushButton, QVBoxLayout, QWidget # pylint: disable=no-name-in-module
from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg
from matplotlib.figure import Figure
import os
import subprocess


class Graph(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent, Qt.WindowType.Window)
        self.setWindowTitle("Graph")
        self.resize(800, 460)

        self.run_text = ""
        self.times = []
        self.body1 = []
        self.body2 = []
        self.body1_true = []
        self.body2_true = []

        self.animation_timer = QTimer(self)
        self.animation_timer.timeout.connect(self.animation_step)
        self.animation_index = 0

        if Path("run.csv").is_file():
            self.load_csv("run.csv")

        self.figure = Figure(figsize=(6, 4), facecolor="#FFF8F3", layout="constrained")
        self.canvas = FigureCanvasQTAgg(self.figure)
        self.axes = self.figure.add_subplot(111)

        self.axes.set_facecolor("#FFF8F3")
        self.axes.set_xlabel("Time (s)", color="#48363F")
        self.axes.set_ylabel("Temperature (°C)", color="#48363F")
        self.axes.set_xlim(0, 1)
        self.axes.set_ylim(0, 200)

        self.axes.spines["top"].set_visible(False)
        self.axes.spines["right"].set_visible(False)
        self.axes.spines["left"].set_color("#AD9896")
        self.axes.spines["bottom"].set_color("#AD9896")
        self.axes.tick_params(colors="#68555F", length=3)

        self.body1_line, = self.axes.plot([], [], color="#AE3848", linewidth=2, label="Body 1 · Numerical")
        self.body1_true_line, = self.axes.plot([], [], color="#AE3848", linewidth=2, linestyle="--", label="Body 1 · Analytical")
        self.body2_line, = self.axes.plot([], [], color="#40639A", linewidth=2, label="Body 2 · Numerical")
        self.body2_true_line, = self.axes.plot([], [], color="#40639A", linewidth=2, linestyle="--", label="Body 2 · Analytical")

        self.body_choice = QComboBox()
        self.body_choice.addItems(["All bodies", "Body 1", "Body 2"])

        self.clear_button = QPushButton("Clear")
    

        self.draw_button = QPushButton("Draw")
        self.draw_button.setObjectName("graphDrawButton")

        self.animate_button = QPushButton("Animate Graph")
        self.animate_button.setObjectName("graphAnimateButton")
        self.animate_button.setCheckable(True)

        self.load_button = QPushButton("Load Save")

        self.save_number = QSpinBox()
        self.save_number.setRange(1, 99)
        self.save_number.setValue(1)
        self.save_number.setFixedWidth(40)


        load_row = QHBoxLayout()
        load_row.addWidget(self.load_button)
        load_row.addWidget(self.save_number)

        self.load_message = QLabel()
        self.load_message.setWordWrap(True)

        self.export_button = QPushButton("Export to CSV")

        controls_panel = QFrame()
        controls_panel.setObjectName("graphControls")
        controls_panel.setFixedWidth(190)

        controls = QVBoxLayout(controls_panel)
        controls.setContentsMargins(14, 16, 14, 16)
        controls.setSpacing(8)
        controls.addWidget(QLabel("Show"))
        controls.addWidget(self.body_choice)
        controls.addWidget(self.draw_button)
        controls.addWidget(self.animate_button)
        controls.addSpacing(8)
        controls.addLayout(load_row)
        controls.addWidget(self.load_message)
        controls.addStretch()
        controls.addWidget(self.export_button)
        controls.addWidget(self.clear_button)

        layout = QHBoxLayout(self)
        layout.setContentsMargins(14, 14, 14, 14)
        layout.setSpacing(12)
        layout.addWidget(self.canvas, 1)
        layout.addWidget(controls_panel)

        self.clear_button.clicked.connect(self.clear_graph)
        self.draw_button.clicked.connect(self.draw_graph)
        self.load_button.clicked.connect(self.load_save)
        self.export_button.clicked.connect(self.export_csv)

    def load_csv(self, filename):
        with open(filename, "r") as file:
            self.run_text = file.read()

        self.animation_timer.stop()
        self.animation_index = 0

        self.times.clear()
        self.body1.clear()
        self.body2.clear()
        self.body1_true.clear()
        self.body2_true.clear()

        lines = self.run_text.strip().splitlines()

        for line in lines[1:]:
            if line.strip():
                row = []

                for value in line.split(","):
                    if value.strip() == "":
                        row.append(None)
                    else:
                        row.append(float(value))

                self.times.append(row[0])
                self.body1.append(row[1])
                self.body2.append(row[2])
                self.body1_true.append(row[3])
                self.body2_true.append(row[4])
    def clear_graph(self):
        self.animation_timer.stop()
        self.animation_index = 0

        for line in self.axes.lines:
            line.set_data([], [])

        legend = self.axes.get_legend()
        if legend is not None:
            legend.remove()

        self.canvas.draw_idle()

    def load_save(self):
        number = self.save_number.value()
        filename = f"export_{number}.csv"

        if not Path(filename).is_file():
            self.load_message.setText("This save doesn't exist")
            return

        self.load_csv(filename)
        self.load_message.setText(f"Save {number} loaded")

    def draw_graph(self):
        self.animation_timer.stop()
        self.animation_index = 0

        if len(self.times) == 0:
            self.load_message.setText("No saved samples")
            return

        selected = self.body_choice.currentText()
        show_body1 = selected in ("All bodies", "Body 1")
        show_body2 = selected in ("All bodies", "Body 2")

        self.body1_line.set_visible(show_body1)
        self.body1_true_line.set_visible(show_body1)
        self.body2_line.set_visible(show_body2)
        self.body2_true_line.set_visible(show_body2)

        lines = []

        if show_body1 and self.body1[0] is not None:
            lines.append(self.body1_line)
        if show_body1 and self.body1_true[0] is not None:
            lines.append(self.body1_true_line)
        if show_body2 and self.body2[0] is not None:
            lines.append(self.body2_line)
        if show_body2 and self.body2_true[0] is not None:
            lines.append(self.body2_true_line)

        self.axes.legend(handles=lines, frameon=False)

        if self.animate_button.isChecked():
            self.animation_step()

            if self.animation_index < len(self.times):
                dt = self.times[1] - self.times[0]
                self.animation_timer.start(max(1, round(dt * 1000)))
        else:
            self.body1_line.set_data(self.times, self.body1)
            self.body1_true_line.set_data(self.times, self.body1_true)
            self.body2_line.set_data(self.times, self.body2)
            self.body2_true_line.set_data(self.times, self.body2_true)

            self.axes.relim(visible_only=True)
            self.axes.margins(x=0.02, y=0.05)
            self.axes.autoscale()
            self.canvas.draw_idle()

    def animation_step(self):
        self.animation_index += 1
        end = self.animation_index
        times = self.times[:end]

        self.body1_line.set_data(times, self.body1[:end])
        self.body1_true_line.set_data(times, self.body1_true[:end])
        self.body2_line.set_data(times, self.body2[:end])
        self.body2_true_line.set_data(times, self.body2_true[:end])

        self.axes.relim(visible_only=True)
        self.axes.margins(x=0.02, y=0.05)
        self.axes.autoscale()
        self.canvas.draw_idle()

        if end >= len(self.times):
            self.animation_timer.stop()

    def export_csv(self):
        if len(self.times) == 0:
            return

        number = 1
        filename = f"export_{number}.csv"

        while Path(filename).exists():
            number += 1
            filename = f"export_{number}.csv"

        with open(filename, "w", encoding="utf-8") as file:
            file.write(self.run_text)

        if sys.platform == "win32":
            os.startfile(filename)
        elif sys.platform == "darwin":
            subprocess.Popen(["open", filename])
        else:
            subprocess.Popen(["xdg-open", filename])


if __name__ == "__main__":
    app = QApplication(sys.argv)
    app.setStyle("Fusion")

    style_file = Path(__file__).with_name("style.qss")
    app.setStyleSheet(style_file.read_text(encoding="utf-8"))

    window = Graph()
    window.show()

    sys.exit(app.exec())