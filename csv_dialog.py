from PyQt6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QPushButton, 
    QFileDialog, QTextEdit, QLabel, QMessageBox
)
from PyQt6.QtCore import pyqtSignal
import pandas as pd
import os

try:
    from tabs.prediction_analysis_dialog import PredictionAnalysisDialog
    PREDICTION_AVAILABLE = True
except ImportError:
    PREDICTION_AVAILABLE = False

try:
    from tabs.logged_data_viewer import LoggedDataViewer
    LOGGED_VIEWER_AVAILABLE = True
except ImportError:
    LOGGED_VIEWER_AVAILABLE = False

class CSVDialog(QDialog):
    # Signal to emit loaded CSV data for simulation
    csv_data_loaded = pyqtSignal(pd.DataFrame)
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("📊 CSV Viewer & Analysis")
        self.setGeometry(200, 200, 1000, 700)
        self.current_csv_path = None
        self.parent_widget = parent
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
                padding: 10px 15px;
                border: none;
                border-radius: 5px;
                font-size: 13px;
                font-weight: bold;
                margin: 2px;
            }
            QPushButton:hover {
                background-color: #2980b9;
            }
            QPushButton#PredictionButton {
                background-color: #9b59b6;
            }
            QPushButton#PredictionButton:hover {
                background-color: #8e44ad;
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

        # Header
        self.label = QLabel("� CSV Viewer & Prediction Analysis")
        self.label.setStyleSheet("font-size: 18px; font-weight: bold; color: #5dade2; padding: 10px;")
        layout.addWidget(self.label)

        # Button layout
        button_layout = QHBoxLayout()
        
        # View logged data button
        self.view_logged_btn = QPushButton("📋 View Logged Data")
        self.view_logged_btn.clicked.connect(self.view_logged_data)
        if not LOGGED_VIEWER_AVAILABLE:
            self.view_logged_btn.setEnabled(False)
        button_layout.addWidget(self.view_logged_btn)
        
        # Download logged data button
        self.download_btn = QPushButton("💾 Download Logged Data")
        self.download_btn.clicked.connect(self.download_logged_data)
        button_layout.addWidget(self.download_btn)
        
        # Prediction analysis button
        self.prediction_btn = QPushButton("🔮 Prediction Analysis")
        self.prediction_btn.setObjectName("PredictionButton")
        self.prediction_btn.clicked.connect(self.open_prediction_analysis)
        self.prediction_btn.setEnabled(False)  # Disabled until CSV is loaded
        if not PREDICTION_AVAILABLE:
            self.prediction_btn.setToolTip("Prediction libraries not available")
        button_layout.addWidget(self.prediction_btn)
        
        layout.addLayout(button_layout)

        # File info label
        self.file_info_label = QLabel("No file loaded")
        self.file_info_label.setStyleSheet("color: #95a5a6; font-style: italic;")
        layout.addWidget(self.file_info_label)

        # Text area for CSV content
        self.text_area = QTextEdit()
        self.text_area.setReadOnly(True)
        layout.addWidget(self.text_area)

        self.setLayout(layout)

    def download_logged_data(self):
        """Download the logged sensor data CSV file"""
        try:
            # Get the logged data file path from parent dashboard
            logged_csv_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), "sensor_data.csv")
            
            if not os.path.exists(logged_csv_path):
                QMessageBox.warning(self, "No Data", 
                                  "📊 No logged data available.\n\n"
                                  "Data logging starts automatically when XBee connects.\n"
                                  "Connect to XBee to begin collecting telemetry data.")
                return
            
            # Ask user where to save the file
            save_path, _ = QFileDialog.getSaveFileName(
                self, 
                "Save Logged Data", 
                f"telemetry_data_{pd.Timestamp.now().strftime('%Y%m%d_%H%M%S')}.csv",
                "CSV Files (*.csv)"
            )
            
            if save_path:
                # Copy the logged data to selected location
                import shutil
                shutil.copy2(logged_csv_path, save_path)
                
                # Also load it in the viewer
                self._load_csv_file(save_path, emit_signal=False)
                
                QMessageBox.information(self, "Download Complete", 
                                      f"✅ Logged data saved successfully!\n\n"
                                      f"📁 Saved to: {os.path.basename(save_path)}\n"
                                      f"📊 File loaded in viewer for analysis.")
        except Exception as e:
            QMessageBox.critical(self, "Download Error", 
                               f"❌ Failed to download logged data:\n{str(e)}")
    
    def view_logged_data(self):
        """Open the logged data viewer dialog"""
        try:
            # Get data logger from parent
            parent = self.parent()
            while parent is not None:
                if hasattr(parent, 'data_logger'):
                    # Open logged data viewer
                    viewer = LoggedDataViewer(parent.data_logger, self)
                    viewer.exec()
                    return
                parent = parent.parent()
            
            QMessageBox.warning(self, "Error", 
                              "❌ Could not access data logger.\n"
                              "Please try again from the main dashboard.")
        except Exception as e:
            QMessageBox.critical(self, "Error", 
                               f"❌ Failed to open logged data viewer:\n{str(e)}")

    def _load_csv_file(self, path, emit_signal=False):
        """Helper method to load CSV file."""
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
                raise Exception("Could not decode CSV file with any standard encoding")
            
            # Display CSV content
            self.text_area.setText(df.to_string())
            
            # Update file info
            file_size = os.path.getsize(path) / 1024  # KB
            row_count = len(df)
            self.file_info_label.setText(
                f"📁 File: {os.path.basename(path)} | "
                f"📊 Rows: {row_count} | "
                f"💾 Size: {file_size:.1f} KB"
            )
            
            # Store path and enable buttons
            self.current_csv_path = path
            
            if PREDICTION_AVAILABLE and row_count > 10:
                self.prediction_btn.setEnabled(True)
                self.prediction_btn.setToolTip("Click to generate predictions and analysis")
            else:
                self.prediction_btn.setEnabled(False)
                if not PREDICTION_AVAILABLE:
                    self.prediction_btn.setToolTip("Prediction libraries not available")
                else:
                    self.prediction_btn.setToolTip("Insufficient data for prediction (minimum 10 records required)")
            
            # Emit signal if requested (for dashboard simulation)
            if emit_signal:
                self.csv_data_loaded.emit(df)
                # Generate mission log from CSV data
                self._generate_mission_log(df, path)
                # Show success message
                QMessageBox.information(self, "CSV Loaded Successfully", 
                                      f"✅ CSV data loaded with {row_count} records.\n"
                                      f"📊 Data is now being displayed in live graphs.\n"
                                      f"📈 Switch to 'Plotting' tab to view the simulation.")
                    
        except Exception as e:
            self.text_area.setText(f"Error loading CSV: {e}")
            self.file_info_label.setText("❌ Failed to load file")
            self.prediction_btn.setEnabled(False)

    def open_prediction_analysis(self):
        """Open prediction analysis dialog."""
        if not self.current_csv_path:
            QMessageBox.warning(self, "No File", "Please load a CSV file first.")
            return
            
        if not PREDICTION_AVAILABLE:
            QMessageBox.warning(self, "Feature Unavailable", 
                              "Prediction analysis requires additional libraries.\n"
                              "Please install: scikit-learn, pandas, matplotlib")
            return
        
        try:
            # Open prediction analysis dialog
            prediction_dialog = PredictionAnalysisDialog(self.current_csv_path, self)
            prediction_dialog.exec()
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Failed to open prediction analysis:\n{str(e)}")
    
    def _generate_mission_log(self, df, csv_path):
        """Generate mission log based on loaded CSV data"""
        try:
            from datetime import datetime
            
            # Create mission log filename
            log_filename = f"mission_log_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"
            log_path = os.path.join(os.path.dirname(csv_path), log_filename)
            
            # Analyze data for mission events
            mission_events = self._analyze_mission_events(df)
            
            # Write mission log
            with open(log_path, 'w', encoding='utf-8') as log_file:
                log_file.write("="*60 + "\n")
                log_file.write("MISSION LOG - RUDRA GROUND STATION\n")
                log_file.write("="*60 + "\n")
                log_file.write(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
                log_file.write(f"Source CSV: {os.path.basename(csv_path)}\n")
                log_file.write(f"Total Data Points: {len(df)}\n\n")
                
                # Mission summary
                log_file.write("MISSION SUMMARY:\n")
                log_file.write("-" * 40 + "\n")
                
                if 'mission_time' in df.columns:
                    duration = df['mission_time'].max() if not df['mission_time'].empty else 0
                    log_file.write(f"Mission Duration: {duration:.1f} seconds ({duration/60:.1f} minutes)\n")
                
                if 'altitude' in df.columns:
                    max_alt = df['altitude'].max() if not df['altitude'].empty else 0
                    log_file.write(f"Maximum Altitude: {max_alt:.1f} m\n")
                
                if 'temperature' in df.columns:
                    temp_range = f"{df['temperature'].min():.1f}°C to {df['temperature'].max():.1f}°C"
                    log_file.write(f"Temperature Range: {temp_range}\n")
                
                if 'pressure' in df.columns:
                    pressure_range = f"{df['pressure'].min():.1f} to {df['pressure'].max():.1f} hPa"
                    log_file.write(f"Pressure Range: {pressure_range}\n")
                
                # Mission events
                log_file.write("\nMISSION EVENTS:\n")
                log_file.write("-" * 40 + "\n")
                for event in mission_events:
                    log_file.write(f"{event}\n")
                
                # Data quality assessment
                log_file.write("\nDATA QUALITY:\n")
                log_file.write("-" * 40 + "\n")
                missing_data = df.isnull().sum()
                for column, missing_count in missing_data.items():
                    if missing_count > 0:
                        log_file.write(f"Missing data in {column}: {missing_count} points\n")
                
                if missing_data.sum() == 0:
                    log_file.write("✓ No missing data points detected\n")
                
                log_file.write("\n" + "="*60 + "\n")
                log_file.write("End of Mission Log\n")
                log_file.write("="*60 + "\n")
            
            print(f"📋 Mission log generated: {log_filename}")
            
        except Exception as e:
            print(f"Error generating mission log: {str(e)}")
    
    def _analyze_mission_events(self, df):
        """Analyze CSV data to identify significant mission events"""
        events = []
        
        try:
            # Launch detection
            if 'altitude' in df.columns and len(df) > 1:
                if df['altitude'].iloc[0] < 10 and df['altitude'].max() > 50:
                    events.append("🚀 LAUNCH DETECTED - Altitude increase from ground level")
                
                # Peak altitude
                max_alt_idx = df['altitude'].idxmax()
                max_alt = df['altitude'].iloc[max_alt_idx]
                if 'mission_time' in df.columns:
                    time_at_peak = df['mission_time'].iloc[max_alt_idx]
                    events.append(f"📈 APOGEE REACHED - {max_alt:.1f}m at T+{time_at_peak:.1f}s")
                else:
                    events.append(f"📈 MAXIMUM ALTITUDE - {max_alt:.1f}m")
            
            # Temperature warnings
            if 'temperature' in df.columns:
                max_temp = df['temperature'].max()
                min_temp = df['temperature'].min()
                if max_temp > 60:
                    events.append(f"🌡️ HIGH TEMPERATURE WARNING - {max_temp:.1f}°C")
                if min_temp < -20:
                    events.append(f"❄️ LOW TEMPERATURE WARNING - {min_temp:.1f}°C")
            
            # Battery monitoring
            if 'battery' in df.columns:
                min_battery = df['battery'].min()
                if min_battery < 20:
                    events.append(f"🔋 LOW BATTERY WARNING - {min_battery:.1f}%")
                
                # Battery drain rate
                if len(df) > 10:
                    initial_battery = df['battery'].iloc[0]
                    final_battery = df['battery'].iloc[-1]
                    drain_rate = initial_battery - final_battery
                    if drain_rate > 0:
                        events.append(f"🔌 BATTERY CONSUMPTION - {drain_rate:.1f}% total drain")
            
            # Signal strength issues
            if 'signal_strength' in df.columns:
                min_signal = df['signal_strength'].min()
                if min_signal < 30:
                    events.append(f"📶 WEAK SIGNAL WARNING - Minimum {min_signal:.1f}%")
            
            # Pressure analysis (altitude correlation)
            if 'pressure' in df.columns and 'altitude' in df.columns:
                pressure_change = df['pressure'].iloc[0] - df['pressure'].iloc[-1]
                altitude_change = df['altitude'].iloc[-1] - df['altitude'].iloc[0]
                if abs(pressure_change) > 50:  # Significant pressure change
                    events.append(f"🌪️ ATMOSPHERIC PRESSURE CHANGE - {pressure_change:.1f} hPa")
            
            if not events:
                events.append("📊 NOMINAL MISSION - No significant events detected")
                
        except Exception as e:
            events.append(f"⚠️ Event analysis error: {str(e)}")
        
        return events
