from PyQt6.QtWidgets import QDialog, QVBoxLayout, QTextEdit, QLabel, QPushButton
from datetime import datetime

class LogDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("📜 Mission Logs")
        self.setMinimumSize(600, 400)

        layout = QVBoxLayout()

        self.label = QLabel("📜 Mission Logs")
        layout.addWidget(self.label)

        self.log_area = QTextEdit()
        self.log_area.setReadOnly(True)
        layout.addWidget(self.log_area)

        self.add_btn = QPushButton("Add Log")
        self.add_btn.clicked.connect(self.add_log)
        layout.addWidget(self.add_btn)

        self.setLayout(layout)

    def add_log(self):
        timestamp = datetime.now().strftime("%H:%M:%S")
        self.log_area.append(f"[{timestamp}] Mission event recorded.")
