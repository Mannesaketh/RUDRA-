from PyQt6.QtWidgets import QDialog, QVBoxLayout, QTextEdit, QLabel, QPushButton, QWidget, QHBoxLayout, QFrame
from PyQt6.QtCore import Qt, QTimer
from PyQt6.QtGui import QFont
from datetime import datetime


class MissionStageBar(QWidget):
    def __init__(self):
        super().__init__()
        self.stages = [
            "START_TEST", "LAUNCH", "ASCEND", "SEPARATE_PAYLOAD",
            "BEGIN_DESCENT", "DEPLOY_AEROBRAKE", "LAND"
        ]
        self.current_stage = 0

        layout = QHBoxLayout()
        layout.setSpacing(20)
        layout.setContentsMargins(0, 0, 0, 0)

        self.stage_labels = []
        for stage in self.stages:
            label = QLabel(stage)
            label.setFont(QFont("Segoe UI", 11, QFont.Weight.Bold))
            label.setAlignment(Qt.AlignmentFlag.AlignCenter)
            label.setFixedHeight(40)
            label.setFixedWidth(150)
            label.setFrameShape(QFrame.Shape.Box)
            label.setStyleSheet("background-color: gray; color: white; border-radius: 8px;")
            layout.addWidget(label)
            self.stage_labels.append(label)

        self.setLayout(layout)

        # Timer for animation
        self.timer = QTimer()
        self.timer.timeout.connect(self.animate_stage)
        self.timer.start(3000)  # Every 3 seconds

    def animate_stage(self):
        if self.current_stage < len(self.stage_labels):
            # Reset previous stages to green (completed)
            for i in range(self.current_stage):
                self.stage_labels[i].setStyleSheet("background-color: green; color: white; border-radius: 8px;")

            # Highlight current stage (yellow)
            self.stage_labels[self.current_stage].setStyleSheet("background-color: orange; color: black; border-radius: 8px;")
            self.current_stage += 1
        else:
            # Once completed, loop back
            self.current_stage = 0
            for label in self.stage_labels:
                label.setStyleSheet("background-color: gray; color: white; border-radius: 8px;")


class LogDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Mission Logs")
        self.setGeometry(200, 200, 600, 400)
        self.setStyleSheet("""
            QDialog {
                background-color: #2c3e50;
                color: #ecf0f1;
            }
            QLabel {
                color: #ecf0f1;
                font-size: 14px;
                margin-bottom: 5px;
            }
            QPushButton {
                background-color: #3498db;
                color: white;
                padding: 10px;
                border: none;
                border-radius: 5px;
                font-size: 13px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #2980b9;
            }
            QTextEdit {
                background-color: #34495e;
                color: #ecf0f1;
                border: 1px solid #34495e;
                border-radius: 5px;
                padding: 5px;
            }
        """)
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout()

        # Add mission stage bar at the top
        self.stage_bar = MissionStageBar()
        layout.addWidget(self.stage_bar)

        self.label = QLabel("📜 Mission Logs")
        layout.addWidget(self.label)

        self.log_area = QTextEdit()
        self.log_area.setReadOnly(True)
        layout.addWidget(self.log_area)

        self.add_btn = QPushButton("Add Log Entry")
        self.add_btn.clicked.connect(self.add_log)
        layout.addWidget(self.add_btn)

        self.setLayout(layout)

    def add_log(self):
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        self.log_area.append(f"[{timestamp}] Mission event recorded.")
