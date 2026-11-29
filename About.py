from pathlib import Path

from PySide6.QtCore import Qt  # pylint: disable=no-name-in-module
from PySide6.QtGui import QPixmap  # pylint: disable=no-name-in-module
from PySide6.QtWidgets import QApplication, QWidget, QLabel, QFrame, QPushButton, QVBoxLayout  # pylint: disable=no-name-in-module


class AboutWindow(QWidget):
    def __init__(self):
        super().__init__()

        self.setWindowTitle("About")
        self.resize(460, 640)

        self.setStyleSheet("""
            QWidget {
                background-color: #151518;
                color: #f5f0ed;
                font-family: Arial;
                font-size: 15px;
            }

            QLabel {
                background: transparent;
                border: none;
            }

            QPushButton {
                background-color: #a83242;
                color: #ffffff;
                border: 1px solid #c54656;
                border-radius: 10px;
                padding: 12px 24px;
            }

            QPushButton:hover {
                background-color: #c54656;
            }

            QPushButton:pressed {
                background-color: #812432;
            }
        """)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 24, 24, 24)
        layout.setSpacing(18)

        card = QFrame()
        card.setStyleSheet("""
            QFrame {
                background-color: #222226;
                border: 1px solid #403136;
                border-radius: 16px;
            }

            QLabel {
                background: transparent;
                border: none;
            }
        """)

        card_layout = QVBoxLayout(card)
        card_layout.setContentsMargins(24, 26, 24, 26)
        card_layout.setSpacing(16)

        title = QLabel("ABOUT")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        title.setStyleSheet("""
            color: #ef8894;
            font-size: 16px;
            font-weight: bold;
        """)
        card_layout.addWidget(title)

        product_label = QLabel("Project Name: Heat Transfer")
        product_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        product_label.setWordWrap(True)
        product_label.setStyleSheet("""
            color: #fff7f2;
            font-size: 24px;
            font-weight: bold;
        """)
        card_layout.addWidget(product_label)

        line = QFrame()
        line.setFixedHeight(3)
        line.setStyleSheet("""
            background-color: #a83242;
            border: none;
            border-radius: 1px;
        """)
        card_layout.addWidget(line)

        self.image_label = QLabel()
        self.image_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.image_label.setMinimumHeight(240)

        image_path = Path(__file__).parent / "dog.jpg"
        picture = QPixmap(str(image_path))

        if picture.isNull():
            self.image_label.setText("Your photo here")
            self.image_label.setStyleSheet("""
                background-color: #2c272b;
                color: #c9b9bd;
                border: 1px dashed #80505a;
                border-radius: 12px;
            """)
        else:
            picture = picture.scaled(320, 240, Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation)
            self.image_label.setPixmap(picture)

        card_layout.addWidget(self.image_label)

        name_label = QLabel("Sagi")
        name_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        name_label.setStyleSheet("""
            color: #fff7f2;
            font-size: 26px;
            font-weight: bold;
        """)
        card_layout.addWidget(name_label)

        email_label = QLabel('<a href="mailto:sagivine85@gmail.com" style="color: #ef8894;">sagivine85@gmail.com</a>')
        email_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        email_label.setOpenExternalLinks(True)
        card_layout.addWidget(email_label)

        linkedin_label = QLabel("LinkedIn\nאין לי חשבון מסיבות אישיות.")
        linkedin_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        linkedin_label.setWordWrap(True)
        linkedin_label.setStyleSheet("""
            color: #c9b9bd;
            font-size: 14px;
        """)
        card_layout.addWidget(linkedin_label)

        layout.addWidget(card)

        self.close_button = QPushButton("Close")
        self.close_button.clicked.connect(self.close)
        layout.addWidget(self.close_button)
        
        github_label = QLabel('<a href="https://github.com/sagivine85-dotcom/heat_transffer" style="color: #ef8894;">Heat Transfer on GitHub</a>')
        github_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        github_label.setOpenExternalLinks(True)
        card_layout.addWidget(github_label)


if __name__ == "__main__":
    app = QApplication([])
    window = AboutWindow()
    window.show()
    app.exec()