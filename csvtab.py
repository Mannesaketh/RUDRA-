from PyQt6.QtWidgets import QWidget, QVBoxLayout, QPushButton, QFileDialog, QLabel, QTextEdit
import pandas as pd

class CSVTab(QWidget):
    def __init__(self):
        super().__init__()
        layout = QVBoxLayout()

        self.label = QLabel("📂 CSV Viewer")
        layout.addWidget(self.label)

        self.load_btn = QPushButton("Load CSV")
        self.load_btn.clicked.connect(self.load_csv)
        layout.addWidget(self.load_btn)

        self.text_area = QTextEdit()
        layout.addWidget(self.text_area)

        self.setLayout(layout)

    def load_csv(self):
        path, _ = QFileDialog.getOpenFileName(self, "Open CSV", "", "CSV Files (*.csv)")
        if path:
            try:
                # Try different encodings to handle various file formats
                encodings = ['utf-8', 'latin-1', 'iso-8859-1', 'cp1252']
                df = None
                
                for encoding in encodings:
                    try:
                        df = pd.read_csv(path, encoding=encoding)
                        break
                    except UnicodeDecodeError:
                        continue
                
                if df is None:
                    self.text_area.setText("Error: Could not decode CSV file with any standard encoding")
                else:
                    self.text_area.setText(df.to_string())
            except Exception as e:
                self.text_area.setText(f"Error loading CSV: {str(e)}")
