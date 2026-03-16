from PyQt6.QtWidgets import QDialog, QVBoxLayout, QPushButton, QFileDialog, QLabel, QTextEdit
import pandas as pd

class CSVDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("📂 CSV Viewer")
        self.setMinimumSize(800, 600)

        layout = QVBoxLayout()

        self.label = QLabel("📂 CSV Viewer")
        layout.addWidget(self.label)

        self.load_btn = QPushButton("Load CSV")
        self.load_btn.clicked.connect(self.load_csv)
        layout.addWidget(self.load_btn)

        self.text_area = QTextEdit()
        self.text_area.setReadOnly(True)
        layout.addWidget(self.text_area)

        self.setLayout(layout)

    def load_csv(self):
        path, _ = QFileDialog.getOpenFileName(self, "Open CSV", "", "CSV Files (*.csv)")
        if path:
            try:
                encodings = ['utf-8', 'latin-1', 'iso-8859-1', 'cp1252']
                df = None
                for encoding in encodings:
                    try:
                        df = pd.read_csv(path, encoding=encoding)
                        break
                    except UnicodeDecodeError:
                        continue

                if df is None:
                    self.text_area.setText("❌ Could not decode CSV file.")
                else:
                    self.text_area.setText(df.to_string())
            except Exception as e:
                self.text_area.setText(f"Error loading CSV: {str(e)}")
