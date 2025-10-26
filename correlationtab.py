from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, 
    QPushButton, QTextEdit, QTableWidget, QTableWidgetItem,
    QMessageBox, QProgressBar, QFrame, QFileDialog
)
from PyQt6.QtCore import Qt, QThread, pyqtSignal
import os
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.figure import Figure
import matplotlib
matplotlib.use('Qt5Agg')

# Try to import required modules
CORRELATION_AVAILABLE = True
try:
    from scipy.stats import pearsonr
except ImportError:
    print("Warning: scipy not available, using numpy correlation")
    pearsonr = None


class SimpleCorrelationWorker(QThread):
    """Simplified worker thread for correlation analysis."""
    
    progress_updated = pyqtSignal(int)
    analysis_completed = pyqtSignal(dict)
    error_occurred = pyqtSignal(str)
    
    def __init__(self, csv_path):
        super().__init__()
        self.csv_path = csv_path
    
    def run(self):
        try:
            self.progress_updated.emit(20)
            
            # Load data
            if not os.path.exists(self.csv_path):
                self.error_occurred.emit("CSV file not found.")
                return
            
            # Try different encodings to handle various file formats
            encodings = ['utf-8', 'latin-1', 'iso-8859-1', 'cp1252']
            data = None
            
            for encoding in encodings:
                try:
                    data = pd.read_csv(self.csv_path, encoding=encoding)
                    break
                except UnicodeDecodeError:
                    continue
            
            if data is None:
                self.error_occurred.emit("Could not decode CSV file. Please check file encoding.")
                return
                
            if len(data) < 10:
                self.error_occurred.emit("Insufficient data for analysis (minimum 10 records required).")
                return
            
            self.progress_updated.emit(50)
            
            # Analyze correlations between parameters
            results = self.analyze_parameter_correlations(data)
            
            self.progress_updated.emit(100)
            self.analysis_completed.emit(results)
            
        except Exception as e:
            self.error_occurred.emit(f"Error during analysis: {str(e)}")
    
    def analyze_parameter_correlations(self, data):
        """Analyze correlations between different sensor parameters."""
        numeric_columns = []
        
        # Get numeric columns
        for col in data.columns:
            if col not in ['Timestamp', 'Mission Time (s)']:
                try:
                    pd.to_numeric(data[col])
                    numeric_columns.append(col)
                except:
                    continue
        
        if len(numeric_columns) < 2:
            return {'correlations': {}, 'parameter_list': []}
        
        correlations = {}
        
        for i, col1 in enumerate(numeric_columns):
            for j, col2 in enumerate(numeric_columns):
                if i <= j:  # Only calculate upper triangle
                    continue
                    
                try:
                    # Convert to numeric
                    data1 = pd.to_numeric(data[col1], errors='coerce').dropna()
                    data2 = pd.to_numeric(data[col2], errors='coerce').dropna()
                    
                    # Align data (same indices)
                    common_indices = data1.index.intersection(data2.index)
                    if len(common_indices) < 5:
                        continue
                    
                    values1 = data1[common_indices].values
                    values2 = data2[common_indices].values
                    
                    # Calculate correlation
                    if pearsonr is not None:
                        correlation, p_value = pearsonr(values1, values2)
                    else:
                        correlation = np.corrcoef(values1, values2)[0, 1]
                        p_value = 0.0
                    
                    # Store results
                    pair_name = f"{col1} vs {col2}"
                    correlations[pair_name] = {
                        'correlation': correlation,
                        'p_value': p_value,
                        'param1': col1,
                        'param2': col2,
                        'values1': values1[:20],  # Store first 20 values for plotting
                        'values2': values2[:20],
                        'strength': self.get_correlation_strength(correlation)
                    }
                    
                except Exception as e:
                    print(f"Error calculating correlation for {col1} vs {col2}: {e}")
                    continue
        
        return {
            'correlations': correlations,
            'parameter_list': numeric_columns,
            'analysis_type': 'Parameter Cross-Correlation'
        }
    
    def get_correlation_strength(self, correlation):
        """Classify correlation strength."""
        abs_corr = abs(correlation)
        if abs_corr >= 0.8:
            return "Very Strong"
        elif abs_corr >= 0.6:
            return "Strong"
        elif abs_corr >= 0.4:
            return "Moderate"
        elif abs_corr >= 0.2:
            return "Weak"
        else:
            return "Very Weak"


class SimpleCorrelationPlotWidget(QWidget):
    """Simplified widget for displaying correlation plots."""
    
    def __init__(self):
        super().__init__()
        self.figure = Figure(figsize=(12, 8))
        self.canvas = FigureCanvas(self.figure)
        
        layout = QVBoxLayout()
        layout.addWidget(self.canvas)
        self.setLayout(layout)
    
    def plot_correlations(self, correlation_data):
        """Plot correlation results."""
        self.figure.clear()
        
        correlations = correlation_data.get('correlations', {})
        if not correlations:
            ax = self.figure.add_subplot(1, 1, 1)
            ax.text(0.5, 0.5, 'No correlation data available', 
                   ha='center', va='center', transform=ax.transAxes, fontsize=16)
            self.canvas.draw()
            return
        
        # Plot top correlations
        sorted_correlations = sorted(correlations.items(), 
                                   key=lambda x: abs(x[1]['correlation']), 
                                   reverse=True)
        
        # Take top 6 correlations for plotting
        top_correlations = sorted_correlations[:6]
        
        if len(top_correlations) == 0:
            ax = self.figure.add_subplot(1, 1, 1)
            ax.text(0.5, 0.5, 'No significant correlations found', 
                   ha='center', va='center', transform=ax.transAxes, fontsize=16)
            self.canvas.draw()
            return
        
        # Create subplots
        cols = 3
        rows = (len(top_correlations) + cols - 1) // cols
        
        for i, (pair_name, corr_data) in enumerate(top_correlations):
            ax = self.figure.add_subplot(rows, cols, i + 1)
            
            values1 = corr_data['values1']
            values2 = corr_data['values2']
            correlation = corr_data['correlation']
            strength = corr_data['strength']
            
            # Scatter plot
            ax.scatter(values1, values2, alpha=0.7, s=40, color='blue')
            
            # Trend line
            if len(values1) > 1 and len(values2) > 1:
                try:
                    z = np.polyfit(values1, values2, 1)
                    p = np.poly1d(z)
                    x_trend = np.linspace(min(values1), max(values1), 100)
                    ax.plot(x_trend, p(x_trend), 'r-', alpha=0.8, linewidth=2)
                except:
                    pass
            
            # Labels and title
            param1 = corr_data['param1'].replace(' (%)', '').replace(' (°C)', '').replace(' (m)', '').replace(' (hPa)', '')
            param2 = corr_data['param2'].replace(' (%)', '').replace(' (°C)', '').replace(' (m)', '').replace(' (hPa)', '')
            
            ax.set_xlabel(param1, fontsize=9)
            ax.set_ylabel(param2, fontsize=9)
            ax.set_title(f'{param1} vs {param2}\nr={correlation:.3f} ({strength})', fontsize=10)
            ax.grid(True, alpha=0.3)
        
        self.figure.tight_layout()
        self.canvas.draw()



class CorrelationTab(QWidget):
    """Simplified correlation analysis tab."""
    
    def __init__(self):
        super().__init__()
        self.correlation_data = None
        self.csv_path = None
        
        self.setStyleSheet("""
            QWidget {
                background-color: #1c252e;
                color: #ecf0f1;
            }
            QLabel {
                color: #ecf0f1;
                font-size: 13px;
            }
            QLabel#HeaderLabel {
                font-size: 18px;
                font-weight: bold;
                color: #5dade2;
                padding: 10px;
            }
            QPushButton {
                background-color: #27ae60;
                color: white;
                padding: 12px 20px;
                border: none;
                border-radius: 8px;
                font-size: 13px;
                font-weight: bold;
                margin: 5px;
            }
            QPushButton:hover {
                background-color: #229954;
            }
            QPushButton#AnalyzeButton {
                background-color: #3498db;
            }
            QPushButton#AnalyzeButton:hover {
                background-color: #2980b9;
            }
            QTextEdit, QTableWidget {
                background-color: #2c3e50;
                color: #ecf0f1;
                border: 1px solid #34495e;
                border-radius: 5px;
                font-family: 'Consolas', 'Courier New', monospace;
                font-size: 11px;
            }
            QTableWidget::item {
                padding: 8px;
                border-bottom: 1px solid #34495e;
            }
            QProgressBar {
                border: 2px solid #34495e;
                border-radius: 5px;
                background-color: #2c3e50;
                text-align: center;
                color: white;
            }
            QProgressBar::chunk {
                background-color: #3498db;
                border-radius: 3px;
            }
        """)
        
        self.init_ui()
    
    def init_ui(self):
        layout = QVBoxLayout()
        layout.setSpacing(15)
        
        # Header
        header = QLabel("📊 Sensor Parameter Correlation Analysis")
        header.setObjectName("HeaderLabel")
        header.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(header)
        
        # Control panel
        control_layout = QHBoxLayout()
        
        # Auto-detect button
        self.auto_detect_btn = QPushButton("🔍 Auto-Detect Data")
        self.auto_detect_btn.setObjectName("AnalyzeButton")
        self.auto_detect_btn.clicked.connect(self.auto_detect_data)
        control_layout.addWidget(self.auto_detect_btn)
        
        # Load CSV button
        self.load_csv_btn = QPushButton("📂 Load CSV File")
        self.load_csv_btn.clicked.connect(self.load_csv_file)
        control_layout.addWidget(self.load_csv_btn)
        
        # Analyze button
        self.analyze_btn = QPushButton("📈 Analyze Correlations")
        self.analyze_btn.setEnabled(False)
        self.analyze_btn.clicked.connect(self.start_analysis)
        control_layout.addWidget(self.analyze_btn)
        
        control_layout.addStretch()
        
        control_widget = QWidget()
        control_widget.setLayout(control_layout)
        layout.addWidget(control_widget)
        
        # Status
        self.status_label = QLabel("📄 Click 'Auto-Detect Data' or 'Load CSV File' to begin analysis.")
        self.status_label.setStyleSheet("color: #95a5a6; font-style: italic; padding: 10px;")
        layout.addWidget(self.status_label)
        
        # Progress bar
        self.progress_bar = QProgressBar()
        self.progress_bar.setVisible(False)
        layout.addWidget(self.progress_bar)
        
        # Plot widget
        self.plot_widget = SimpleCorrelationPlotWidget()
        layout.addWidget(self.plot_widget)
        
        # Results table
        results_label = QLabel("📊 Correlation Results")
        results_label.setObjectName("HeaderLabel")
        layout.addWidget(results_label)
        
        self.results_table = QTableWidget()
        self.results_table.setColumnCount(4)
        self.results_table.setHorizontalHeaderLabels(['Parameter Pair', 'Correlation', 'Strength', 'P-Value'])
        self.results_table.setMaximumHeight(300)
        layout.addWidget(self.results_table)
        
        self.setLayout(layout)
    
    def auto_detect_data(self):
        """Auto-detect sensor data CSV file."""
        # Look for sensor_data.csv in the main directory
        sensor_csv = os.path.join(os.path.dirname(os.path.dirname(__file__)), "sensor_data.csv")
        
        if os.path.exists(sensor_csv):
            self.csv_path = sensor_csv
            try:
                # Try different encodings
                encodings = ['utf-8', 'latin-1', 'iso-8859-1', 'cp1252']
                data = None
                
                for encoding in encodings:
                    try:
                        data = pd.read_csv(sensor_csv, encoding=encoding)
                        break
                    except UnicodeDecodeError:
                        continue
                
                if data is None:
                    self.status_label.setText("❌ Error: Could not decode CSV file")
                    return
                    
                self.status_label.setText(f"✅ Auto-detected sensor_data.csv with {len(data)} records")
                self.analyze_btn.setEnabled(True)
            except Exception as e:
                self.status_label.setText(f"❌ Error reading auto-detected file: {str(e)}")
        else:
            self.status_label.setText("❌ No sensor_data.csv found. Use 'Load CSV File' instead.")
    
    def load_csv_file(self):
        """Load custom CSV file."""
        file_path, _ = QFileDialog.getOpenFileName(
            self, "Select CSV File", "", "CSV Files (*.csv)")
        
        if file_path:
            self.csv_path = file_path
            try:
                # Try different encodings
                encodings = ['utf-8', 'latin-1', 'iso-8859-1', 'cp1252']
                data = None
                
                for encoding in encodings:
                    try:
                        data = pd.read_csv(file_path, encoding=encoding)
                        break
                    except UnicodeDecodeError:
                        continue
                
                if data is None:
                    self.status_label.setText("❌ Error: Could not decode CSV file")
                    return
                    
                filename = os.path.basename(file_path)
                self.status_label.setText(f"✅ Loaded {filename} with {len(data)} records")
                self.analyze_btn.setEnabled(True)
            except Exception as e:
                self.status_label.setText(f"❌ Error reading file: {str(e)}")
    
    def start_analysis(self):
        """Start correlation analysis."""
        if not self.csv_path:
            QMessageBox.warning(self, "No Data", "Please load a CSV file first.")
            return
        
        self.analyze_btn.setEnabled(False)
        self.progress_bar.setVisible(True)
        self.progress_bar.setValue(0)
        
        # Start worker thread
        self.worker = SimpleCorrelationWorker(self.csv_path)
        self.worker.progress_updated.connect(self.progress_bar.setValue)
        self.worker.analysis_completed.connect(self.display_results)
        self.worker.error_occurred.connect(self.handle_error)
        self.worker.start()
    
    def display_results(self, results):
        """Display analysis results."""
        self.correlation_data = results
        
        # Update plot
        self.plot_widget.plot_correlations(results)
        
        # Update table
        correlations = results.get('correlations', {})
        self.results_table.setRowCount(len(correlations))
        
        for row, (pair_name, data) in enumerate(correlations.items()):
            self.results_table.setItem(row, 0, QTableWidgetItem(pair_name))
            self.results_table.setItem(row, 1, QTableWidgetItem(f"{data['correlation']:.3f}"))
            self.results_table.setItem(row, 2, QTableWidgetItem(data['strength']))
            self.results_table.setItem(row, 3, QTableWidgetItem(f"{data['p_value']:.4f}"))
        
        self.results_table.resizeColumnsToContents()
        
        self.progress_bar.setVisible(False)
        self.analyze_btn.setEnabled(True)
        
        QMessageBox.information(self, "Analysis Complete", 
                              f"Correlation analysis completed!\nFound {len(correlations)} parameter correlations.")
    
    def handle_error(self, error_message):
        """Handle analysis errors."""
        self.progress_bar.setVisible(False)
        self.analyze_btn.setEnabled(True)
        QMessageBox.critical(self, "Analysis Error", error_message)