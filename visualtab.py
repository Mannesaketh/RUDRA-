from PyQt6.QtWidgets import QWidget, QVBoxLayout, QLabel, QGridLayout, QGroupBox, QHBoxLayout
from PyQt6.QtGui import QFont
from PyQt6.QtCore import Qt, QTimer
import random

class VisualTab(QWidget):
    def __init__(self):
        super().__init__()
        # Enhanced space-themed styling for 3D simulation
        self.setStyleSheet("""
            QWidget {
                background: qlineargradient(x1: 0, y1: 0, x2: 1, y2: 1,
                    stop: 0 #0f1419, stop: 0.5 #1a1f2e, stop: 1 #0d1117);
                color: #e6edf3;
            }
            QGroupBox {
                background: qlineargradient(x1: 0, y1: 0, x2: 1, y2: 1,
                    stop: 0 #161b22, stop: 0.5 #21262d, stop: 1 #30363d);
                border: 2px solid #58a6ff;
                border-radius: 15px;
                margin-top: 20px;
                font-size: 18px;
                font-weight: bold;
                color: #58a6ff;
                padding-top: 25px;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                subcontrol-position: top center;
                padding: 10px 20px;
                background: qlineargradient(x1: 0, y1: 0, x2: 1, y2: 0,
                    stop: 0 #1f6feb, stop: 0.5 #58a6ff, stop: 1 #79c0ff);
                color: #ffffff;
                border: 2px solid #1f6feb;
                border-radius: 8px;
                font-weight: bold;
                font-size: 16px;
            }
            QLabel {
                color: #e6edf3;
                font-size: 14px;
                margin-bottom: 5px;
                padding: 3px;
            }
            QLabel#TitleLabel {
                color: #79c0ff;
                font-size: 24px;
                font-weight: bold;
                margin-bottom: 20px;
                padding: 15px;
                background: qlineargradient(x1: 0, y1: 0, x2: 1, y2: 0,
                    stop: 0 #161b22, stop: 1 #21262d);
                border: 1px solid #30363d;
                border-radius: 10px;
            }
            QLabel#ValueLabel {
                font-weight: bold;
                color: #a5f3fc;
                font-size: 16px;
                background-color: #0d1117;
                padding: 8px 12px;
                border: 1px solid #1f6feb;
                border-radius: 6px;
                margin-left: 10px;
            }
            QLabel#PositionLabel {
                color: #7dd3fc;
                background: qlineargradient(x1: 0, y1: 0, x2: 1, y2: 0,
                    stop: 0 #0c4a6e, stop: 1 #075985);
                border: 1px solid #0284c7;
                border-radius: 5px;
                padding: 5px;
            }
            QLabel#OrientationLabel {
                color: #86efac;
                background: qlineargradient(x1: 0, y1: 0, x2: 1, y2: 0,
                    stop: 0 #14532d, stop: 1 #166534);
                border: 1px solid #16a34a;
                border-radius: 5px;
                padding: 5px;
            }
        """)

        main_layout = QVBoxLayout()
        main_layout.setSpacing(20)
        main_layout.setContentsMargins(15, 15, 15, 15)

        # Enhanced title for the simulation
        title_label = QLabel("� CANSAT 3D SIMULATION CONTROL CENTER")
        title_label.setObjectName("TitleLabel")
        title_label.setFont(QFont("Segoe UI", 20, QFont.Weight.Bold))
        title_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        main_layout.addWidget(title_label)

        # Position tracking group (medium size)
        position_group_box = QGroupBox("🌍 Position Tracking")
        position_group_box.setFixedSize(400, 250)  # Medium size box
        position_layout = QGridLayout()
        position_layout.setSpacing(15)
        position_layout.setContentsMargins(20, 30, 20, 20)

        self.labels = {}
        self._add_data_row(position_layout, 0, "🔵 X Position (m):", "x_pos", "0.00", "PositionLabel")
        self._add_data_row(position_layout, 1, "🔴 Y Position (m):", "y_pos", "0.00", "PositionLabel")
        self._add_data_row(position_layout, 2, "🟢 Z Position (m):", "z_pos", "0.00", "PositionLabel")

        position_group_box.setLayout(position_layout)

        # Orientation tracking group (medium size)
        orientation_group_box = QGroupBox("🧭 Orientation Tracking")
        orientation_group_box.setFixedSize(400, 250)  # Medium size box
        orientation_layout = QGridLayout()
        orientation_layout.setSpacing(15)
        orientation_layout.setContentsMargins(20, 30, 20, 20)

        self._add_data_row(orientation_layout, 0, "↻ Roll (°):", "roll", "0.00", "OrientationLabel")
        self._add_data_row(orientation_layout, 1, "↕ Pitch (°):", "pitch", "0.00", "OrientationLabel")
        self._add_data_row(orientation_layout, 2, "↺ Yaw (°):", "yaw", "0.00", "OrientationLabel")

        orientation_group_box.setLayout(orientation_layout)

        # Create horizontal layout for side-by-side boxes
        tracking_layout = QHBoxLayout()
        tracking_layout.setSpacing(20)
        
        # Add both boxes to horizontal layout
        tracking_layout.addWidget(position_group_box)
        tracking_layout.addWidget(orientation_group_box)
        
        # Add the horizontal layout to main layout
        main_layout.addLayout(tracking_layout)
        main_layout.addStretch()
        self.setLayout(main_layout)

        # Timer for updating dummy data
        self.timer = QTimer()
        self.timer.timeout.connect(self.update_simulation_data)
        self.timer.start(100)  # Update every 100 ms for smoother simulation

    def _add_data_row(self, layout, row, label_text, key, initial_value, label_style=None):
        """Add a label + value pair to the simulation grid with enhanced styling."""
        label = QLabel(label_text)
        if label_style:
            label.setObjectName(label_style)
        label.setFont(QFont("Segoe UI", 14, QFont.Weight.Medium))
        
        value_label = QLabel(initial_value)
        value_label.setObjectName("ValueLabel")
        value_label.setFont(QFont("Consolas", 14, QFont.Weight.Bold))
        value_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        
        self.labels[key] = value_label

        layout.addWidget(label, row, 0, Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter)
        layout.addWidget(value_label, row, 1, Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)

    def update_simulation_data(self):
        """Update simulation values with enhanced visual feedback."""
        # Position updates with larger ranges for dramatic effect
        x_pos = random.uniform(-500, 500)
        y_pos = random.uniform(-500, 500)
        z_pos = random.uniform(0, 1000)  # Altitude
        
        # Orientation updates
        roll = random.uniform(-180, 180)
        pitch = random.uniform(-90, 90)
        yaw = random.uniform(0, 360)
        
        # Update with formatted values and units
        self.labels["x_pos"].setText(f"{x_pos:.2f} m")
        self.labels["y_pos"].setText(f"{y_pos:.2f} m")
        self.labels["z_pos"].setText(f"{z_pos:.2f} m")
        self.labels["roll"].setText(f"{roll:.1f}°")
        self.labels["pitch"].setText(f"{pitch:.1f}°")
        self.labels["yaw"].setText(f"{yaw:.1f}°")
