from PyQt6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QPushButton, QLabel, 
    QTabWidget, QWidget, QScrollArea, QTextEdit, QTableWidget, 
    QTableWidgetItem, QMessageBox, QProgressBar, QSplitter
)
from PyQt6.QtCore import Qt, QThread, pyqtSignal
from PyQt6.QtGui import QFont, QColor
import matplotlib.pyplot as plt
from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.figure import Figure
import numpy as np
import os

try:
    from sensor_predictor import SensorPredictor
    PREDICTOR_AVAILABLE = True
except ImportError:
    PREDICTOR_AVAILABLE = False


class PredictionWorker(QThread):
    """Worker thread for generating predictions to avoid UI freezing."""
    
    progress_updated = pyqtSignal(int)
    analysis_completed = pyqtSignal(dict)
    error_occurred = pyqtSignal(str)
    
    def __init__(self, csv_path):
        super().__init__()
        self.csv_path = csv_path
    
    def run(self):
        try:
            if not PREDICTOR_AVAILABLE:
                self.error_occurred.emit("Prediction libraries not available. Please install scikit-learn and pandas.")
                return
                
            self.progress_updated.emit(20)
            predictor = SensorPredictor(self.csv_path)
            
            self.progress_updated.emit(50)
            analysis = predictor.get_all_analysis()
            
            if analysis is None:
                self.error_occurred.emit("Failed to generate predictions. Check if sufficient data exists.")
                return
                
            self.progress_updated.emit(100)
            self.analysis_completed.emit(analysis)
            
        except Exception as e:
            self.error_occurred.emit(f"Error during analysis: {str(e)}")


class PredictionPlotWidget(QWidget):
    """Widget for displaying prediction plots."""
    
    def __init__(self):
        super().__init__()
        self.figure = Figure(figsize=(12, 8))
        self.canvas = FigureCanvas(self.figure)
        
        layout = QVBoxLayout()
        layout.addWidget(self.canvas)
        self.setLayout(layout)
    
    def plot_predictions(self, analysis_data):
        """Plot actual vs predicted values for all parameters."""
        self.figure.clear()
        
        predictions = analysis_data.get('predictions', {})
        if not predictions:
            ax = self.figure.add_subplot(1, 1, 1)
            ax.text(0.5, 0.5, 'No predictions available', 
                   ha='center', va='center', transform=ax.transAxes, fontsize=16)
            self.canvas.draw()
            return
        
        # Create subplots for each parameter
        n_params = len(predictions)
        cols = 3
        rows = (n_params + cols - 1) // cols
        
        for i, (param, pred_data) in enumerate(predictions.items()):
            ax = self.figure.add_subplot(rows, cols, i + 1)
            
            # Plot predicted values
            times = pred_data['times']
            values = pred_data['values']
            accuracy = pred_data['performance']['accuracy']
            
            ax.plot(times, values, 'r-', linewidth=2, alpha=0.8, label='Predicted')
            ax.fill_between(times, values * 0.95, values * 1.05, alpha=0.2, color='red')
            
            ax.set_title(f'{param}\nAccuracy: {accuracy:.1f}%', fontsize=10)
            ax.set_xlabel('Future Time (s)', fontsize=8)
            ax.set_ylabel('Value', fontsize=8)
            ax.grid(True, alpha=0.3)
            ax.legend(fontsize=8)
            
            # Rotate x-axis labels for better readability
            ax.tick_params(axis='x', rotation=45, labelsize=8)
            ax.tick_params(axis='y', labelsize=8)
        
        self.figure.tight_layout()
        self.canvas.draw()


class PredictionAnalysisDialog(QDialog):
    """Comprehensive dialog for displaying prediction analysis and summaries."""
    
    def __init__(self, csv_path, parent=None):
        super().__init__(parent)
        self.csv_path = csv_path
        self.analysis_data = None
        
        self.setWindowTitle("📊 Sensor Prediction Analysis")
        self.setGeometry(100, 100, 1400, 900)
        self.setStyleSheet("""
            QDialog {
                background-color: #1c252e;
                color: #ecf0f1;
            }
            QTabWidget::pane {
                border: 2px solid #2c3e50;
                border-radius: 8px;
                background-color: #222b33;
            }
            QTabBar::tab {
                background: #34495e;
                color: #ecf0f1;
                padding: 12px 25px;
                border-top-left-radius: 8px;
                border-top-right-radius: 8px;
                font-size: 13px;
                font-weight: bold;
                margin-right: 2px;
            }
            QTabBar::tab:selected {
                background: #5dade2;
                color: white;
            }
            QTabBar::tab:hover {
                background: #4a6fa5;
            }
            QLabel {
                color: #ecf0f1;
                font-size: 13px;
            }
            QLabel#HeaderLabel {
                font-size: 16px;
                font-weight: bold;
                color: #5dade2;
                padding: 10px;
            }
            QLabel#MetricLabel {
                font-size: 14px;
                font-weight: bold;
                color: #f1c40f;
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
            QPushButton#AnalyzeButton {
                background-color: #3498db;
            }
            QPushButton#AnalyzeButton:hover {
                background-color: #2980b9;
            }
            QPushButton#CloseButton {
                background-color: #e74c3c;
            }
            QPushButton#CloseButton:hover {
                background-color: #c0392b;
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
            QTableWidget::item:selected {
                background-color: #5dade2;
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
        header = QLabel("🔮 Sensor Data Prediction & Analysis")
        header.setObjectName("HeaderLabel")
        header.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(header)
        
        # Progress bar
        self.progress_bar = QProgressBar()
        self.progress_bar.setVisible(False)
        layout.addWidget(self.progress_bar)
        
        # Control buttons
        control_layout = QHBoxLayout()
        
        self.analyze_btn = QPushButton("🔍 Generate Predictions")
        self.analyze_btn.setObjectName("AnalyzeButton")
        self.analyze_btn.clicked.connect(self.start_analysis)
        control_layout.addWidget(self.analyze_btn)
        
        control_layout.addStretch()
        
        close_btn = QPushButton("❌ Close")
        close_btn.setObjectName("CloseButton")
        close_btn.clicked.connect(self.close)
        control_layout.addWidget(close_btn)
        
        layout.addLayout(control_layout)
        
        # Tab widget for different analysis views
        self.tabs = QTabWidget()
        
        # Predictions tab
        self.predictions_tab = self.create_predictions_tab()
        self.tabs.addTab(self.predictions_tab, "📈 Predictions")
        
        # Actual data summary tab
        self.actual_summary_tab = self.create_summary_tab("actual")
        self.tabs.addTab(self.actual_summary_tab, "📊 Actual Data Summary")
        
        # Predicted data summary tab
        self.predicted_summary_tab = self.create_summary_tab("predicted")
        self.tabs.addTab(self.predicted_summary_tab, "🔮 Predicted Data Summary")
        
        # Comparison tab
        self.comparison_tab = self.create_comparison_tab()
        self.tabs.addTab(self.comparison_tab, "⚖️ Comparison Analysis")
        
        layout.addWidget(self.tabs)
        self.setLayout(layout)
    
    def create_predictions_tab(self):
        """Create tab for prediction plots."""
        widget = QWidget()
        layout = QVBoxLayout()
        
        info_label = QLabel("📈 Future Sensor Value Predictions (Next 30 seconds)")
        info_label.setObjectName("HeaderLabel")
        layout.addWidget(info_label)
        
        self.plot_widget = PredictionPlotWidget()
        layout.addWidget(self.plot_widget)
        
        widget.setLayout(layout)
        return widget
    
    def create_summary_tab(self, summary_type):
        """Create tab for data summaries."""
        widget = QWidget()
        layout = QVBoxLayout()
        
        title = "📊 Actual Data Statistics" if summary_type == "actual" else "🔮 Predicted Data Statistics"
        info_label = QLabel(title)
        info_label.setObjectName("HeaderLabel")
        layout.addWidget(info_label)
        
        # Table for statistics
        table = QTableWidget()
        table.setColumnCount(7)
        table.setHorizontalHeaderLabels([
            'Parameter', 'Mean', 'Std Dev', 'Min', 'Max', 'Trend', 'Stability'
        ])
        
        # Store reference for updating
        if summary_type == "actual":
            self.actual_table = table
        else:
            self.predicted_table = table
        
        layout.addWidget(table)
        
        widget.setLayout(layout)
        return widget
    
    def create_comparison_tab(self):
        """Create tab for comparison analysis."""
        widget = QWidget()
        layout = QVBoxLayout()
        
        info_label = QLabel("⚖️ Actual vs Predicted Comparison")
        info_label.setObjectName("HeaderLabel")
        layout.addWidget(info_label)
        
        # Comparison table
        self.comparison_table = QTableWidget()
        self.comparison_table.setColumnCount(6)
        self.comparison_table.setHorizontalHeaderLabels([
            'Parameter', 'Actual Mean', 'Predicted Mean', 'Difference', 'Trend Match', 'Accuracy %'
        ])
        
        layout.addWidget(self.comparison_table)
        
        # Summary text
        summary_label = QLabel("📋 Analysis Summary:")
        summary_label.setObjectName("HeaderLabel")
        layout.addWidget(summary_label)
        
        self.summary_text = QTextEdit()
        self.summary_text.setMaximumHeight(150)
        layout.addWidget(self.summary_text)
        
        widget.setLayout(layout)
        return widget
    
    def start_analysis(self):
        """Start prediction analysis in background thread."""
        if not os.path.exists(self.csv_path):
            QMessageBox.warning(self, "Error", "CSV file not found!")
            return
        
        self.analyze_btn.setEnabled(False)
        self.progress_bar.setVisible(True)
        self.progress_bar.setValue(0)
        
        # Start worker thread
        self.worker = PredictionWorker(self.csv_path)
        self.worker.progress_updated.connect(self.progress_bar.setValue)
        self.worker.analysis_completed.connect(self.display_analysis)
        self.worker.error_occurred.connect(self.handle_error)
        self.worker.start()
    
    def display_analysis(self, analysis_data):
        """Display the completed analysis results."""
        self.analysis_data = analysis_data
        
        # Update plots
        self.plot_widget.plot_predictions(analysis_data)
        
        # Update tables
        self.update_summary_table(self.actual_table, analysis_data.get('actual_summary', {}))
        self.update_summary_table(self.predicted_table, analysis_data.get('predicted_summary', {}))
        self.update_comparison_table(analysis_data.get('comparison', {}))
        
        # Update summary text
        self.update_summary_text(analysis_data)
        
        self.progress_bar.setVisible(False)
        self.analyze_btn.setEnabled(True)
        
        QMessageBox.information(self, "Analysis Complete", 
                              "Prediction analysis completed successfully!")
    
    def update_summary_table(self, table, summary_data):
        """Update summary table with statistics."""
        # Filter out non-parameter entries
        param_data = {k: v for k, v in summary_data.items() 
                     if k not in ['mission_info', 'prediction_info']}
        
        table.setRowCount(len(param_data))
        
        for row, (param, stats) in enumerate(param_data.items()):
            table.setItem(row, 0, QTableWidgetItem(param))
            table.setItem(row, 1, QTableWidgetItem(f"{stats.get('mean', 0):.2f}"))
            table.setItem(row, 2, QTableWidgetItem(f"{stats.get('std', 0):.2f}"))
            table.setItem(row, 3, QTableWidgetItem(f"{stats.get('min', 0):.2f}"))
            table.setItem(row, 4, QTableWidgetItem(f"{stats.get('max', 0):.2f}"))
            table.setItem(row, 5, QTableWidgetItem(str(stats.get('trend', 'N/A'))))
            table.setItem(row, 6, QTableWidgetItem(f"{stats.get('stability', 0):.1f}%"))
        
        table.resizeColumnsToContents()
    
    def update_comparison_table(self, comparison_data):
        """Update comparison table."""
        self.comparison_table.setRowCount(len(comparison_data))
        
        for row, (param, comp) in enumerate(comparison_data.items()):
            self.comparison_table.setItem(row, 0, QTableWidgetItem(param))
            self.comparison_table.setItem(row, 1, QTableWidgetItem(f"{comp.get('actual_mean', 0):.2f}"))
            self.comparison_table.setItem(row, 2, QTableWidgetItem(f"{comp.get('predicted_mean', 0):.2f}"))
            self.comparison_table.setItem(row, 3, QTableWidgetItem(f"{comp.get('mean_difference', 0):.2f}"))
            
            trend_match = "✅ Yes" if comp.get('trend_consistency', False) else "❌ No"
            self.comparison_table.setItem(row, 4, QTableWidgetItem(trend_match))
            self.comparison_table.setItem(row, 5, QTableWidgetItem(f"{comp.get('prediction_accuracy', 0):.1f}%"))
        
        self.comparison_table.resizeColumnsToContents()
    
    def update_summary_text(self, analysis_data):
        """Update summary text with key insights."""
        summary_lines = []
        
        # Analysis timestamp
        timestamp = analysis_data.get('analysis_timestamp', 'Unknown')
        summary_lines.append(f"🕐 Analysis Generated: {timestamp}")
        summary_lines.append("")
        
        # Mission info
        actual_summary = analysis_data.get('actual_summary', {})
        mission_info = actual_summary.get('mission_info', {})
        if mission_info:
            summary_lines.append("📊 MISSION DATA OVERVIEW:")
            summary_lines.append(f"  • Total Records: {mission_info.get('total_records', 0)}")
            summary_lines.append(f"  • Mission Duration: {mission_info.get('duration_minutes', 0):.1f} minutes")
            summary_lines.append(f"  • Sampling Rate: {mission_info.get('sampling_rate', 0):.1f} samples/second")
            summary_lines.append("")
        
        # Prediction info
        pred_summary = analysis_data.get('predicted_summary', {})
        pred_info = pred_summary.get('prediction_info', {})
        if pred_info:
            summary_lines.append("🔮 PREDICTION OVERVIEW:")
            summary_lines.append(f"  • Parameters Predicted: {pred_info.get('total_parameters', 0)}")
            summary_lines.append(f"  • Prediction Horizon: {pred_info.get('prediction_horizon', 0)} seconds")
            summary_lines.append(f"  • Average Accuracy: {pred_info.get('average_accuracy', 0):.1f}%")
            summary_lines.append("")
        
        # Key insights
        comparison = analysis_data.get('comparison', {})
        if comparison:
            summary_lines.append("🎯 KEY INSIGHTS:")
            
            # Find best and worst predictions
            accuracies = [comp.get('prediction_accuracy', 0) for comp in comparison.values()]
            if accuracies:
                best_acc = max(accuracies)
                worst_acc = min(accuracies)
                avg_acc = sum(accuracies) / len(accuracies)
                
                summary_lines.append(f"  • Best Prediction Accuracy: {best_acc:.1f}%")
                summary_lines.append(f"  • Worst Prediction Accuracy: {worst_acc:.1f}%")
                summary_lines.append(f"  • Average Prediction Accuracy: {avg_acc:.1f}%")
            
            # Trend consistency
            consistent_trends = sum(1 for comp in comparison.values() 
                                  if comp.get('trend_consistency', False))
            total_params = len(comparison)
            if total_params > 0:
                trend_percentage = (consistent_trends / total_params) * 100
                summary_lines.append(f"  • Trend Consistency: {consistent_trends}/{total_params} ({trend_percentage:.1f}%)")
        
        self.summary_text.setPlainText('\n'.join(summary_lines))
    
    def handle_error(self, error_message):
        """Handle errors from worker thread."""
        self.progress_bar.setVisible(False)
        self.analyze_btn.setEnabled(True)
        QMessageBox.critical(self, "Analysis Error", error_message)