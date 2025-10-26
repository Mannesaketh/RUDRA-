from PyQt6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QPushButton, 
    QLabel, QFileDialog, QMessageBox, QTextEdit
)
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QFont
import shutil
import os


class CSVDownloadDialog(QDialog):
    """Dialog for viewing and downloading collected sensor data CSV file."""
    
    def __init__(self, csv_path, parent=None):
        super().__init__(parent)
        self.csv_path = csv_path
        self.setWindowTitle("Download Sensor Data CSV")
        self.setGeometry(200, 200, 800, 600)
        self.setStyleSheet("""
            QDialog {
                background-color: #1c252e;
                color: #ecf0f1;
            }
            QLabel {
                color: #ecf0f1;
                font-size: 14px;
            }
            QLabel#TitleLabel {
                font-size: 18px;
                font-weight: bold;
                color: #5dade2;
            }
            QPushButton {
                background-color: #27ae60;
                color: white;
                padding: 10px 20px;
                border: none;
                border-radius: 8px;
                font-size: 13px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #229954;
            }
            QPushButton#CloseButton {
                background-color: #e74c3c;
            }
            QPushButton#CloseButton:hover {
                background-color: #c0392b;
            }
            QPushButton#RefreshButton {
                background-color: #3498db;
            }
            QPushButton#RefreshButton:hover {
                background-color: #2980b9;
            }
            QTextEdit {
                background-color: #2c3e50;
                color: #ecf0f1;
                border: 1px solid #34495e;
                border-radius: 5px;
                font-family: 'Consolas', 'Courier New', monospace;
                font-size: 11px;
            }
        """)
        
        self.init_ui()
    
    def init_ui(self):
        layout = QVBoxLayout()
        layout.setSpacing(15)
        
        # Title
        title = QLabel("📊 Sensor Data CSV File")
        title.setObjectName("TitleLabel")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(title)
        
        # File info
        info_label = QLabel(f"📁 File Location: {self.csv_path}")
        info_label.setWordWrap(True)
        layout.addWidget(info_label)
        
        # File size and record count
        self.stats_label = QLabel()
        self.update_stats()
        layout.addWidget(self.stats_label)
        
        # Preview area
        preview_label = QLabel("📄 File Preview (Last 100 lines):")
        layout.addWidget(preview_label)
        
        self.preview_text = QTextEdit()
        self.preview_text.setReadOnly(True)
        self.load_preview()
        layout.addWidget(self.preview_text)
        
        # Buttons
        button_layout = QHBoxLayout()
        
        # Refresh button
        refresh_btn = QPushButton("🔄 Refresh Preview")
        refresh_btn.setObjectName("RefreshButton")
        refresh_btn.clicked.connect(self.refresh_preview)
        button_layout.addWidget(refresh_btn)
        
        # Download button
        download_btn = QPushButton("⬇️ Download CSV File")
        download_btn.clicked.connect(self.download_csv)
        button_layout.addWidget(download_btn)
        
        # Close button
        close_btn = QPushButton("❌ Close")
        close_btn.setObjectName("CloseButton")
        close_btn.clicked.connect(self.close)
        button_layout.addWidget(close_btn)
        
        layout.addLayout(button_layout)
        
        self.setLayout(layout)
    
    def update_stats(self):
        """Update file statistics."""
        if os.path.exists(self.csv_path):
            file_size = os.path.getsize(self.csv_path)
            size_kb = file_size / 1024
            
            # Count lines (records) with proper encoding handling
            line_count = 0
            encodings = ['utf-8', 'latin-1', 'iso-8859-1', 'cp1252']
            for encoding in encodings:
                try:
                    with open(self.csv_path, 'r', encoding=encoding) as f:
                        line_count = sum(1 for line in f) - 1  # Subtract header
                    break
                except UnicodeDecodeError:
                    continue
            
            self.stats_label.setText(
                f"📈 Total Records: {line_count} | 💾 File Size: {size_kb:.2f} KB"
            )
        else:
            self.stats_label.setText("⚠️ CSV file not found!")
    
    def load_preview(self):
        """Load and display preview of CSV file."""
        if os.path.exists(self.csv_path):
            try:
                # Try different encodings
                encodings = ['utf-8', 'latin-1', 'iso-8859-1', 'cp1252']
                lines = None
                
                for encoding in encodings:
                    try:
                        with open(self.csv_path, 'r', encoding=encoding) as f:
                            lines = f.readlines()
                        break
                    except UnicodeDecodeError:
                        continue
                
                if lines is None:
                    self.preview_text.setPlainText("Error: Could not decode file with any standard encoding")
                else:
                    # Show last 100 lines
                    preview_lines = lines[-100:] if len(lines) > 100 else lines
                    self.preview_text.setPlainText(''.join(preview_lines))
            except Exception as e:
                self.preview_text.setPlainText(f"Error reading file: {str(e)}")
        else:
            self.preview_text.setPlainText("CSV file not found!")
    
    def refresh_preview(self):
        """Refresh the preview and statistics."""
        self.update_stats()
        self.load_preview()
        QMessageBox.information(self, "Refreshed", "Preview updated with latest data!")
    
    def download_csv(self):
        """Download/copy CSV file to user-selected location."""
        if not os.path.exists(self.csv_path):
            QMessageBox.warning(self, "Error", "CSV file not found!")
            return
        
        # Open file dialog to select save location
        default_name = f"RUDRA_SensorData_{os.path.basename(self.csv_path)}"
        file_path, _ = QFileDialog.getSaveFileName(
            self,
            "Save CSV File",
            default_name,
            "CSV Files (*.csv);;All Files (*)"
        )
        
        if file_path:
            try:
                # Copy file to selected location
                shutil.copy2(self.csv_path, file_path)
                QMessageBox.information(
                    self,
                    "Success",
                    f"CSV file successfully saved to:\n{file_path}"
                )
            except Exception as e:
                QMessageBox.critical(
                    self,
                    "Error",
                    f"Failed to save file:\n{str(e)}"
                )
