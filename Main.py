import sys
from pathlib import Path

from PySide6.QtCore import Qt, QTimer # pylint: disable=no-name-in-module
from PySide6.QtWidgets import QApplication, QComboBox, QDoubleSpinBox, QFormLayout, QFrame, QGridLayout, QGroupBox, QHBoxLayout, QLabel, QPushButton, QSlider, QVBoxLayout, QWidget # pylint: disable=no-name-in-module
from Body import Body
from graph import Graph
from About import AboutWindow

TIME_STEP = 0.01
COLOR_STEP = 5

TEMPERATURE_COLORS = [
    "#101015", "#1E1218", "#2C141A", "#3A151D",
    "#49171F", "#571922", "#651B24", "#731D27",
    "#812227", "#8E2826", "#9B2E26", "#A83426",
    "#B63A26", "#C34025", "#D14625", "#DA5028",
    "#E05E2D", "#E76B31", "#ED7936", "#F3873B",
    "#FA943F", "#FFA147", "#FFAE58", "#FFBA6A",
    "#FFC67B", "#FFD38C", "#FFDF9E", "#FFE7AF",
    "#FFEBC0", "#FFF0D1", "#FFF4E2", "#FCF7F0",
    "#EDF0F3", "#DEE8F7", "#CEE1FB", "#BFDAFE",
    "#ABCCFF", "#95BBFF", "#7FAAFF", "#6A9AFF",
    "#548AFF",
]


class HeatTransfer(QWidget):
    def __init__(self):
        super().__init__()
        self.setObjectName("mainWindow")
        self.setWindowTitle("Heat Transfer")
        self.resize(920, 680)

        with open("materials.csv", "r") as file:
            text = file.read()

        lines = text.strip().splitlines()
        lines.pop(0)

        self.materials = {}

        for line in lines:
            if line.strip():
                name, mass, specific_heat = line.split(",")
                self.materials[name.strip()] = [float(mass), float(specific_heat)]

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
        bridge.setMinimumWidth(210)
        bridge.setFixedHeight(14)

        connection = QGridLayout()
        connection.setContentsMargins(0, 0, 0, 0)
        connection.setSpacing(3)
        connection.setRowMinimumHeight(0, 58)
        connection.setRowMinimumHeight(2, 58)
        connection.addLayout(conductivity_fields, 0, 0, Qt.AlignmentFlag.AlignBottom)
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

        for menu in (self.left_material, self.right_material):
            menu.addItem("Custom")
            menu.addItems(list(self.materials))

        self.left_temperature = QLabel()
        self.right_temperature = QLabel()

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
        left_fields.setFieldGrowthPolicy(QFormLayout.FieldGrowthPolicy.AllNonFixedFieldsGrow)
        left_fields.addRow("Material", self.left_material)
        left_fields.addRow("Temperature", self.left_temperature)
        left_fields.addRow("Mass", self.left_mass)
        left_fields.addRow("Specific heat", self.left_specific_heat)

        right_panel = QGroupBox("Body 2")
        right_fields = QFormLayout(right_panel)
        right_fields.setFieldGrowthPolicy(QFormLayout.FieldGrowthPolicy.AllNonFixedFieldsGrow)
        right_fields.addRow("Material", self.right_material)
        right_fields.addRow("Temperature", self.right_temperature)
        right_fields.addRow("Mass", self.right_mass)
        right_fields.addRow("Specific heat", self.right_specific_heat)

        self.start_button = QPushButton("Start")
        self.start_button.setObjectName("startButton")
        self.start_button.setCheckable(True)

        self.graphs_button = QPushButton("Graphs")

        self.elapsed_time = 0.0

        self.time_label = QLabel("0.00 s")
        self.time_label.setObjectName("temperatureReading")
        self.time_label.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.timer = QTimer(self)
        self.timer.timeout.connect(self.timer_method)

        buttons = QVBoxLayout()
        buttons.setSpacing(8)
        buttons.addStretch()
        buttons.addWidget(QLabel("Elapsed time"))
        buttons.addWidget(self.time_label)
        buttons.addWidget(self.start_button)
        buttons.addWidget(self.graphs_button)
        buttons.addStretch()

        body_controls = QHBoxLayout()
        body_controls.setSpacing(14)
        body_controls.addWidget(left_panel, 1)
        body_controls.addLayout(buttons)
        body_controls.addWidget(right_panel, 1)

        self.calculation_mode = QComboBox()
        self.calculation_mode.addItem("Analytical (exact)", "analytical")
        self.calculation_mode.addItem("Numerical (time steps)", "numerical")
        self.calculation_mode.addItem("Compare both", "compare")

        method_panel = QGroupBox("Calculation")
        method_fields = QFormLayout(method_panel)
        method_fields.setFieldGrowthPolicy(QFormLayout.FieldGrowthPolicy.AllNonFixedFieldsGrow)
        method_fields.addRow("Method", self.calculation_mode)
        method_fields.addRow("Time step (Δt)", QLabel(f"{TIME_STEP:g} s"))

        calculation_note = QLabel("Choose Numerical to enable the surroundings.")
        calculation_note.setObjectName("settingsNote")
        calculation_note.setWordWrap(True)
        method_fields.addRow(calculation_note)

        self.environment_button = QPushButton("off")
        self.environment_button.setObjectName("heatModeButton")
        self.environment_button.setCheckable(True)
        self.environment_button.setMinimumWidth(110)
        self.environment_button.setToolTip("Turn heat exchange with the surroundings on or off.")

        environment_label = QLabel("Heat exchange")
        environment_label.setBuddy(self.environment_button)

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

        self.surroundings_panel = QGroupBox("Surroundings")
        self.surroundings_panel.setObjectName("surroundingsPanel")

        surroundings_note = QLabel("(You can change these settings during the simulation.)")
        surroundings_note.setObjectName("settingsNote")
        surroundings_note.setWordWrap(True)

        surroundings_layout = QGridLayout(self.surroundings_panel)
        surroundings_layout.setHorizontalSpacing(12)
        surroundings_layout.setVerticalSpacing(8)
        surroundings_layout.addWidget(environment_label, 0, 0)
        surroundings_layout.addWidget(self.environment_button, 1, 0)
        surroundings_layout.setColumnMinimumWidth(1, 6)
        surroundings_layout.addWidget(ambient_label, 0, 2)
        surroundings_layout.addWidget(self.ambient_temperature, 0, 3)
        surroundings_layout.addWidget(conductance_label, 1, 2)
        surroundings_layout.addWidget(self.ambient_conductance, 1, 3)
        surroundings_layout.addWidget(surroundings_note, 2, 0, 1, 4)
        surroundings_layout.setColumnStretch(3, 1)

        settings = QHBoxLayout()
        settings.setSpacing(14)
        settings.addWidget(method_panel, 2)
        settings.addWidget(self.surroundings_panel, 3)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(22, 16, 22, 20)
        layout.setSpacing(12)
        layout.addLayout(header)
        layout.addWidget(diagram)
        layout.addLayout(body_controls)
        layout.addLayout(settings)

        self.left_slider.valueChanged.connect(self.left_temperature_changed)
        self.right_slider.valueChanged.connect(self.right_temperature_changed)
        self.left_material.currentTextChanged.connect(self.left_material_changed)
        self.right_material.currentTextChanged.connect(self.right_material_changed)

        self.about_button.clicked.connect(self.open_about)
        self.start_button.toggled.connect(self.start_stop_button_method)
        self.graphs_button.clicked.connect(self.open_graphs)
        self.environment_button.toggled.connect(self.update_environment_fields)
        self.calculation_mode.currentIndexChanged.connect(self.update_calculation_mode)

        self.left_temperature_changed(self.left_slider.value())
        self.right_temperature_changed(self.right_slider.value())
        self.update_environment_fields()
        self.update_calculation_mode()

    def left_temperature_changed(self, value):
        self.update_temperature(value, self.left_temperature, self.left_body)

    def right_temperature_changed(self, value):
        self.update_temperature(value, self.right_temperature, self.right_body)

    def update_temperature(self, value, label, body):
        label.setText(f"{value:.1f} °C")
        color_index = int(value // COLOR_STEP)
        color_index = max(0, min(color_index, len(TEMPERATURE_COLORS) - 1))
        color = TEMPERATURE_COLORS[color_index]
        body.setStyleSheet(f"background-color: {color};")

    def left_material_changed(self, name):
        self.select_material(name, self.left_mass, self.left_specific_heat)

    def right_material_changed(self, name):
        self.select_material(name, self.right_mass, self.right_specific_heat)

    def set_active(self, widget):
        widget.setEnabled(True)

    def set_inactive(self, widget):
        widget.setEnabled(False)

    def select_material(self, name, mass_field, specific_heat_field):
        if name == "Custom":
            self.set_active(specific_heat_field)
            return

        mass, specific_heat = self.materials[name]
        mass_field.setValue(mass)
        specific_heat_field.setValue(specific_heat)
        self.set_inactive(specific_heat_field)

    def start_stop_button_method(self, checked):
        if checked:
            self.set_inactive(self.calculation_mode)
            self.body1 = Body(mass=self.left_mass.value(), temperature=self.left_slider.value(), specific_heat=self.left_specific_heat.value())
            self.body2 = Body(mass=self.right_mass.value(), temperature=self.right_slider.value(), specific_heat=self.right_specific_heat.value())

            for field in (self.left_material, self.right_material, self.left_mass, self.right_mass, self.left_specific_heat, self.right_specific_heat):
                self.set_inactive(field)

            self.elapsed_time = 0.0
            self.time_label.setText("0.00 s")
            self.start_button.setText("Stop")
            self.timer.start(int(TIME_STEP * 1000))
        else:
            self.set_active(self.calculation_mode)
            self.timer.stop()
            self.start_button.setText("Start")


            with open("run.csv", "w") as file:
                file.write("time,body1_temperature,body2_temperature,body1_true_temperature,body2_true_temperature\n")
                L=max(len(self.body1.temperature_change), len(self.body1.temperature_change_true))
                for i in range(L):
                    time = (i + 1) * TIME_STEP
                    body1_temp = self.body1.temperature_change[i]if i < len(self.body1.temperature_change) else ""
                    body2_temp = self.body2.temperature_change[i]if i < len(self.body2.temperature_change) else ""
                    body1_true_temp = self.body1.temperature_change_true[i] if i < len(self.body1.temperature_change_true) else ""
                    body2_true_temp = self.body2.temperature_change_true[i] if i < len(self.body2.temperature_change_true) else ""
                    file.write(f"{time},{body1_temp},{body2_temp},{body1_true_temp},{body2_true_temp}\n")


            for field in (self.left_material, self.right_material, self.left_mass, self.right_mass):
                self.set_active(field)

            if self.left_material.currentText() == "Custom":
                self.set_active(self.left_specific_heat)

            if self.right_material.currentText() == "Custom":
                self.set_active(self.right_specific_heat)
    def timer_method(self):
        mode = self.calculation_mode.currentData()
        conductivity = self.conductivity.value()

        if mode == "analytical":
            self.body1.true_temperature_step(TIME_STEP, conductivity, self.body2)
            left_temperature = self.body1.temperature_true
            right_temperature = self.body2.temperature_true

        elif mode == "numerical":
            if self.environment_button.isChecked():
                self.body1.temperature_step(TIME_STEP, conductivity, self.body2, environment_temperature=self.ambient_temperature.value(), environment_conductivity=self.ambient_conductance.value())
            else:
                self.body1.temperature_step(TIME_STEP, conductivity, self.body2)

            left_temperature = self.body1.temperature
            right_temperature = self.body2.temperature

        else:
            self.body1.temperature_step(TIME_STEP, conductivity, self.body2)
            self.body1.true_temperature_step(TIME_STEP, conductivity, self.body2)
            left_temperature = self.body1.temperature
            right_temperature = self.body2.temperature

        self.elapsed_time += TIME_STEP
        self.time_label.setText(f"{self.elapsed_time:.2f} s")

        self.left_slider.setValue(round(left_temperature))
        self.right_slider.setValue(round(right_temperature))
        self.left_temperature.setText(f"{left_temperature:.2f} °C")
        self.right_temperature.setText(f"{right_temperature:.2f} °C")

    def update_environment_fields(self):
        if self.environment_button.isChecked():
            self.environment_button.setText("on")
            self.set_active(self.ambient_temperature)
            self.set_active(self.ambient_conductance)
        else:
            self.environment_button.setText("off")
            self.set_inactive(self.ambient_temperature)
            self.set_inactive(self.ambient_conductance)

    def update_calculation_mode(self):
        if self.calculation_mode.currentData() == "numerical":
            self.set_active(self.surroundings_panel)
        else:
            self.environment_button.setChecked(False)
            self.set_inactive(self.surroundings_panel)

    def open_about(self):
        self.about_window = AboutWindow()
        self.about_window.show()

    def open_graphs(self):
        if not Path("run.csv").exists():
            self.graphs_button.setStyleSheet("background-color: #A83242; color: white;")
            QTimer.singleShot(1000,self.reset_graphs_button_style)
            return
         
        self.graph_window = Graph(self)
        self.graph_window.show()
    def reset_graphs_button_style(self):
        self.graphs_button.setStyleSheet("")


if __name__ == "__main__":
    app = QApplication(sys.argv)
    app.setStyle("Fusion")

    style_file = Path(__file__).with_name("style.qss")
    app.setStyleSheet(style_file.read_text(encoding="utf-8"))

    window = HeatTransfer()
    window.show()

    sys.exit(app.exec())