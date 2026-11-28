import sys
from pathlib import Path

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QApplication,
    QCheckBox,
    QComboBox,
    QDoubleSpinBox,
    QFormLayout,
    QFrame,
    QGridLayout,
    QGroupBox,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QSlider,
    QVBoxLayout,
    QWidget,
)


class HeatTransfer(QWidget):
    def __init__(self):
        super().__init__()
        self.setObjectName("mainWindow")
        self.setWindowTitle("Heat Transfer")
        self.resize(920, 680)

        self.materials = []

        title = QLabel("Heat Transfer")
        title.setObjectName("title")

        self.about_button = QPushButton("About")
        self.about_button.setObjectName("aboutButton")

        header = QHBoxLayout()
        header.addWidget(title)
        header.addStretch()
        header.addWidget(self.about_button)

        diagram = QFrame()
        diagram.setObjectName("diagram")

        self.left_body = QFrame()
        self.left_body.setObjectName("leftBody")
        self.left_body.setFixedSize(104, 136)

        self.right_body = QFrame()
        self.right_body.setObjectName("rightBody")
        self.right_body.setFixedSize(104, 136)

        self.left_slider = QSlider(Qt.Orientation.Vertical)
        self.right_slider = QSlider(Qt.Orientation.Vertical)

        for slider in (self.left_slider, self.right_slider):
            slider.setRange(0, 200)
            slider.setFixedSize(26, 136)

        self.left_slider.setValue(200)
        self.right_slider.setValue(0)

        self.conductivity = QDoubleSpinBox()
        self.conductivity.setRange(0.01, 10000)
        self.conductivity.setSingleStep(0.1)
        self.conductivity.setValue(1.00)
        self.conductivity.setSuffix(" W/°C")

        conductivity_label = QLabel("Conductivity")
        conductivity_label.setBuddy(self.conductivity)

        conductivity_fields = QVBoxLayout()
        conductivity_fields.setContentsMargins(18, 0, 18, 0)
        conductivity_fields.setSpacing(3)
        conductivity_fields.addWidget(conductivity_label)
        conductivity_fields.addWidget(self.conductivity)

        bridge = QFrame()
        bridge.setObjectName("bridge")
        bridge.setFixedSize(190, 14)

        connection = QGridLayout()
        connection.setContentsMargins(0, 0, 0, 0)
        connection.setSpacing(3)
        connection.setRowMinimumHeight(0, 58)
        connection.setRowMinimumHeight(2, 58)
        connection.addLayout(
            conductivity_fields, 0, 0, Qt.AlignmentFlag.AlignBottom
        )
        connection.addWidget(bridge, 1, 0)

        bodies = QHBoxLayout()
        bodies.setSpacing(0)
        bodies.addStretch()
        bodies.addWidget(self.left_slider)
        bodies.addSpacing(10)
        bodies.addWidget(self.left_body)
        bodies.addLayout(connection)
        bodies.addWidget(self.right_body)
        bodies.addSpacing(10)
        bodies.addWidget(self.right_slider)
        bodies.addStretch()

        scale = QFrame()
        scale.setObjectName("temperatureScale")
        scale.setFixedSize(190, 10)

        legend = QHBoxLayout()
        legend.setSpacing(8)
        legend.addStretch()
        legend.addWidget(QLabel("0 °C"))
        legend.addWidget(scale)
        legend.addWidget(QLabel("200 °C"))
        legend.addStretch()

        diagram_layout = QVBoxLayout(diagram)
        diagram_layout.setContentsMargins(16, 18, 16, 12)
        diagram_layout.setSpacing(12)
        diagram_layout.addLayout(bodies)
        diagram_layout.addLayout(legend)

        self.left_material = QComboBox()
        self.right_material = QComboBox()

        self.left_temperature = QLabel("200.0 °C")
        self.right_temperature = QLabel("0.0 °C")

        for label in (self.left_temperature, self.right_temperature):
            label.setObjectName("temperatureReading")
            label.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.left_mass = QDoubleSpinBox()
        self.right_mass = QDoubleSpinBox()

        for field in (self.left_mass, self.right_mass):
            field.setRange(0.01, 10000)
            field.setSingleStep(0.1)
            field.setValue(10.00)
            field.setSuffix(" kg")

        self.left_specific_heat = QDoubleSpinBox()
        self.right_specific_heat = QDoubleSpinBox()

        for field in (self.left_specific_heat, self.right_specific_heat):
            field.setRange(0.01, 100000)
            field.setSingleStep(0.01)
            field.setValue(0.40)
            field.setSuffix(" J/(kg·°C)")

        left_panel = QGroupBox("Body 1")
        left_fields = QFormLayout(left_panel)
        left_fields.setFieldGrowthPolicy(
            QFormLayout.FieldGrowthPolicy.AllNonFixedFieldsGrow
        )
        left_fields.addRow("Material", self.left_material)
        left_fields.addRow("Temperature", self.left_temperature)
        left_fields.addRow("Mass", self.left_mass)
        left_fields.addRow("Specific heat", self.left_specific_heat)

        right_panel = QGroupBox("Body 2")
        right_fields = QFormLayout(right_panel)
        right_fields.setFieldGrowthPolicy(
            QFormLayout.FieldGrowthPolicy.AllNonFixedFieldsGrow
        )
        right_fields.addRow("Material", self.right_material)
        right_fields.addRow("Temperature", self.right_temperature)
        right_fields.addRow("Mass", self.right_mass)
        right_fields.addRow("Specific heat", self.right_specific_heat)

        self.start_button = QPushButton("Start")
        self.start_button.setObjectName("startButton")
        self.start_button.setCheckable(True)

        self.graphs_button = QPushButton("Graphs")

        buttons = QVBoxLayout()
        buttons.setSpacing(8)
        buttons.addStretch()
        buttons.addWidget(self.start_button)
        buttons.addWidget(self.graphs_button)
        buttons.addStretch()

        body_controls = QHBoxLayout()
        body_controls.setSpacing(14)
        body_controls.addWidget(left_panel, 1)
        body_controls.addLayout(buttons)
        body_controls.addWidget(right_panel, 1)

        self.calculation_mode = QComboBox()
        self.calculation_mode.addItems([
            "Analytical (exact)",
            "Numerical (time steps)",
            "Compare both",
        ])

        self.time_step = QDoubleSpinBox()
        self.time_step.setDecimals(3)
        self.time_step.setRange(0.001, 60.000)
        self.time_step.setSingleStep(0.01)
        self.time_step.setValue(0.100)
        self.time_step.setSuffix(" s")

        method_panel = QGroupBox("Calculation")
        method_fields = QFormLayout(method_panel)
        method_fields.setFieldGrowthPolicy(
            QFormLayout.FieldGrowthPolicy.AllNonFixedFieldsGrow
        )
        method_fields.addRow("Method", self.calculation_mode)
        method_fields.addRow("Time step (Δt)", self.time_step)

        self.heat_loss = QCheckBox("Heat loss")
        self.heat_loss.setToolTip("Allow heat to leave a body for the surroundings.")

        self.heat_gain = QCheckBox("Heat gain")
        self.heat_gain.setToolTip("Allow heat to enter a body from the surroundings.")

        self.ambient_temperature = QDoubleSpinBox()
        self.ambient_temperature.setDecimals(2)
        self.ambient_temperature.setRange(-273.15, 10000)
        self.ambient_temperature.setSingleStep(1.0)
        self.ambient_temperature.setValue(25.00)
        self.ambient_temperature.setSuffix(" °C")

        self.ambient_conductance = QDoubleSpinBox()
        self.ambient_conductance.setDecimals(2)
        self.ambient_conductance.setRange(0.01, 10000)
        self.ambient_conductance.setSingleStep(0.1)
        self.ambient_conductance.setValue(1.00)
        self.ambient_conductance.setSuffix(" W/°C")

        ambient_label = QLabel("Ambient temperature")
        ambient_label.setBuddy(self.ambient_temperature)

        conductance_label = QLabel("Thermal conductance")
        conductance_label.setBuddy(self.ambient_conductance)

        surroundings_panel = QGroupBox("Surroundings")
        surroundings_panel.setObjectName("surroundingsPanel")

        surroundings_layout = QGridLayout(surroundings_panel)
        surroundings_layout.setHorizontalSpacing(12)
        surroundings_layout.setVerticalSpacing(8)
        surroundings_layout.addWidget(self.heat_loss, 0, 0)
        surroundings_layout.addWidget(self.heat_gain, 1, 0)
        surroundings_layout.setColumnMinimumWidth(1, 6)
        surroundings_layout.addWidget(ambient_label, 0, 2)
        surroundings_layout.addWidget(self.ambient_temperature, 0, 3)
        surroundings_layout.addWidget(conductance_label, 1, 2)
        surroundings_layout.addWidget(self.ambient_conductance, 1, 3)
        surroundings_layout.setColumnStretch(3, 1)

        settings = QHBoxLayout()
        settings.setSpacing(14)
        settings.addWidget(method_panel, 2)
        settings.addWidget(surroundings_panel, 3)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(22, 16, 22, 20)
        layout.setSpacing(12)
        layout.addLayout(header)
        layout.addWidget(diagram)
        layout.addLayout(body_controls)
        layout.addLayout(settings)


if __name__ == "__main__":
    app = QApplication(sys.argv)
    app.setStyle("Fusion")

    style_file = Path(__file__).with_name("style.qss")
    app.setStyleSheet(style_file.read_text(encoding="utf-8"))

    window = HeatTransfer()
    window.show()

    sys.exit(app.exec())