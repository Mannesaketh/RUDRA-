from PyQt6.QtWidgets import QWidget, QVBoxLayout, QLabel, QFrame, QHBoxLayout, QPushButton, QSizePolicy, QGridLayout, QTextEdit, QDialog, QScrollArea
from PyQt6.QtCore import Qt, pyqtSignal, QTimer, QTime
from csvtab import CSVDialog
from logtab import LogDialog
from gps_dialog import GPSDialog


# Import LogDialog for Mission Logs functionality and CSVDialog for CSV functionality
try:
    from csvtab import CSVDialog
    from logtab import LogDialog
    from gps_dialog import GPSDialog
except ImportError:
    LogDialog = None
    CSVDialog = None
    GPSDialog = None

class PowerButton(QPushButton):
    """Custom power button with ON/OFF states"""
    def __init__(self, text, parent=None):
        super().__init__(text, parent)
        self.setCheckable(True)
        self.setMinimumHeight(35)
        self.is_on = False
        self.update_style()

    def update_style(self):
        if self.is_on:
            self.setStyleSheet("""
                QPushButton {
                    background-color: #2ecc71;
                    border: 2px solid #27ae60;
                    border-radius: 8px;
                    color: white;
                    font-weight: bold;
                    font-size: 12px;
                }
                QPushButton:hover {
                    background-color: #27ae60;
                }
            """)
        else:
            self.setStyleSheet("""
                QPushButton {
                    background-color: #e74c3c;
                    border: 2px solid #c0392b;
                    border-radius: 8px;
                    color: white;
                    font-weight: bold;
                    font-size: 12px;
                }
                QPushButton:hover {
                    background-color: #c0392b;
                }
            """)

class TelemetryPanel(QWidget):
    tab_select = pyqtSignal(int)  # Signal emits tab index (0..5)

    def __init__(self):
        super().__init__()
        # Set minimum and maximum width for telemetry panel to maintain readability
        self.setMinimumWidth(280)
        self.setMaximumWidth(350)
        # Set size policy to prefer fixed width but allow some flexibility
        self.setSizePolicy(QSizePolicy.Policy.Preferred, QSizePolicy.Policy.Expanding)
        main_layout = QVBoxLayout()
        main_layout.setSpacing(8)
        main_layout.setContentsMargins(7, 7, 7, 7)
        block_style = (
            "QFrame {background-color: #f2f2f2; border: 1.8px solid #bdbdbd; border-radius: 13px; padding: 8px 10px;}"
        )
        
        # XBee Manager reference for sending commands
        self.xbee_manager = None
        
        # Control panel (initially hidden)
        self.control_panel = self._create_control_panel()
        self.control_panel.setVisible(False)
        main_layout.addWidget(self.control_panel)

        # Top: CONNECTION PANEL
        conn_block = QFrame()
        conn_block.setStyleSheet(block_style)
        conn_layout = QHBoxLayout()
        left_labels, right_vals = QVBoxLayout(), QVBoxLayout()
        for txt in ["CONNECTION:", "MISSION TIME:", "PACKET COUNT:"]:
            left_labels.addWidget(self._keybox(txt))
        self.lbl_conn = self._valbox("DISCONNECTED", "#d63031")
        self.lbl_time = self._valbox("00:00")
        self.lbl_pack = self._valbox("0")
        
        # XBee connection tracking
        self.xbee_connected = False
        self.packet_count = 0
        self.mission_start_time = None
        self.current_port = None
        
        # GPS tracking data
        self.gps_latitude = 17.3850  # Default: Hyderabad
        self.gps_longitude = 78.4867
        self.gps_velocity = 0.0
        self.gps_altitude = 0.0
        
        # Mission timer
        self.mission_timer = QTimer()
        self.mission_timer.timeout.connect(self._update_mission_timer)
        self.mission_elapsed_time = QTime(0, 0, 0)
        for widget in [self.lbl_conn, self.lbl_time, self.lbl_pack]:
            right_vals.addWidget(widget)
        conn_layout.addLayout(left_labels)
        conn_layout.addLayout(right_vals)
        conn_block.setLayout(conn_layout)
        main_layout.addWidget(conn_block)
        
        # FLIGHT PANEL - Reorganized for better fit
        flight_block = QFrame()
        flight_block.setStyleSheet(block_style)
        flight_layout, l1, l2 = QHBoxLayout(), QVBoxLayout(), QVBoxLayout()
        self.flight_keys = [
            ("Altitude", "Altitude_m"),
            ("Temperature", "Temp_C"),
            ("Pressure", "Pressure_Pa"),
            ("Battery", "Battery_pct"),
            ("Light", "Light_lux")  # Added Light Intensity
        ]
        for txt, _ in self.flight_keys:
            l1.addWidget(self._keybox(f"{txt.upper()}:"))
        self.vals_flight = [self._valbox("-") for _ in self.flight_keys]
        for widget in self.vals_flight:
            l2.addWidget(widget)
        flight_layout.addLayout(l1)
        flight_layout.addLayout(l2)
        flight_block.setLayout(flight_layout)
        main_layout.addWidget(flight_block)

        # SENSOR PANEL - New panel for acceleration and comm
        sensor_block = QFrame()
        sensor_block.setStyleSheet(block_style)
        sensor_layout, s1, s2 = QHBoxLayout(), QVBoxLayout(), QVBoxLayout()
        self.sensor_keys = [
            ("Acceleration", "Accel_m_s2"),
            ("Comm", "Comm_pct")
        ]
        for txt, _ in self.sensor_keys:
            s1.addWidget(self._keybox(f"{txt.upper()}:"))
        self.vals_sensor = [self._valbox("-") for _ in self.sensor_keys]
        for widget in self.vals_sensor:
            s2.addWidget(widget)
        sensor_layout.addLayout(s1)
        sensor_layout.addLayout(s2)
        sensor_block.setLayout(sensor_layout)
        main_layout.addWidget(sensor_block)

        # GPS PANEL - Kept same
        gps_block = QFrame()
        gps_block.setStyleSheet(block_style)
        gps_layout, l3, l4 = QHBoxLayout(), QVBoxLayout(), QVBoxLayout()
        self.gps_keys = [
            ("GPS Alt", "GPS_Alt_m"),
            ("Latitude", "Latitude_deg"),
            ("Longitude", "Longitude_deg"),
            ("Velocity", "Velocity_m_s"),
            ("Comm R", "Comm_R_pct")  # Shortened label
        ]
        for txt, _ in self.gps_keys:
            l3.addWidget(self._keybox(f"{txt.upper()}:"))
        self.vals_gps = [self._valbox("-") for _ in self.gps_keys]
        for widget in self.vals_gps:
            l4.addWidget(widget)
        gps_layout.addLayout(l3)
        gps_layout.addLayout(l4)
        gps_block.setLayout(gps_layout)
        main_layout.addWidget(gps_block)

        # Navigation panel (reduced margin)
        nav_outer = QFrame()
        nav_outer.setStyleSheet(
            """
            QFrame { border: 2px solid #bbb; border-radius: 14px; background-color: #d4d7db; margin-top: 5px; }
            """
        )
        nav_grid = QGridLayout()
        nav_grid.setSpacing(6)
        self.tab_btns = []
        names = ["CONTROL", "GPS", "CSV", "MISSION LOGS"]
        for idx, name in enumerate(names):
            btn = QPushButton(name)
            btn.setCheckable(True)
            btn.clicked.connect(lambda checked, ix=idx: self._tab_clicked(ix))
            self.tab_btns.append(btn)
            row, col = divmod(idx, 2)
            nav_grid.addWidget(btn, row, col)
        nav_outer.setLayout(nav_grid)
        main_layout.addWidget(nav_outer, alignment=Qt.AlignmentFlag.AlignBottom)
        self.setLayout(main_layout)

    def _tab_clicked(self, ix):
        for i, btn in enumerate(self.tab_btns):
            btn.setChecked(i == ix)
        # Open full-screen control panel dialog when CONTROL button (index 0) is clicked
        if ix == 0:
            self._show_control_panel_dialog()
        # Open GPS Tracking dialog when GPS button (index 1) is clicked
        elif ix == 1:
            self._show_gps_dialog()
        # Open CSV Viewer dialog when CSV button (index 2) is clicked
        elif ix == 2:
            self._show_csv_viewer_dialog()
        # Open Mission Logs dialog when MISSION LOGS button (index 3) is clicked
        elif ix == 3:
            self._show_mission_logs_dialog()
        
        # Map the new tab indices to original tab indices for compatibility
        # New layout: 0=CONTROL, 1=GPS, 2=CSV, 3=MISSION LOGS
        # Original layout: 0=CONTROL, 1=LIVE-3D, 2=SYS_INFO, 3=GPS, 4=CSV, 5=MISSION LOGS
        tab_mapping = {0: 0, 1: 3, 2: 4, 3: 5}  # Map new indices to original indices
        original_tab_index = tab_mapping.get(ix, ix)
        self.tab_select.emit(original_tab_index)
    
    def _show_control_panel_dialog(self):
        """Show full-screen control panel dialog"""
        dialog = QDialog(self)
        dialog.setWindowTitle("🚀 CONTROL PANEL - RUDRA GROUND STATION")
        dialog.setGeometry(100, 50, 1400, 850)
        dialog.setStyleSheet("""
            QDialog {
                background-color: #1c252e;
                color: #ecf0f1;
            }
        """)
        
        dialog_layout = QVBoxLayout()
        dialog_layout.setSpacing(12)
        dialog_layout.setContentsMargins(20, 15, 20, 15)
        
        # Title
        title = QLabel("🚀 CONTROL PANEL")
        title.setStyleSheet("""
            QLabel {
                font-size: 24px;
                font-weight: bold;
                color: #5dade2;
                padding: 5px;
            }
        """)
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        dialog_layout.addWidget(title)
        
        # Create a main horizontal layout for side-by-side sections
        main_content = QHBoxLayout()
        main_content.setSpacing(15)
        
        # Left Column: Power Controls and Commands
        left_column = QVBoxLayout()
        left_column.setSpacing(12)
        
        # Power Control Section
        power_frame = QFrame()
        power_frame.setStyleSheet("""
            QFrame {
                background-color: #2c3e50;
                border: 2px solid #3498db;
                border-radius: 10px;
                padding: 12px;
            }
        """)
        power_layout = QVBoxLayout()
        power_layout.setSpacing(8)
        
        power_title = QLabel("⚡ POWER CONTROLS")
        power_title.setStyleSheet("font-size: 14px; font-weight: bold; color: #3498db;")
        power_layout.addWidget(power_title)
        
        power_btn_layout = QHBoxLayout()
        power_btn_layout.setSpacing(12)
        
        # System Power Button
        self.system_power_dialog = PowerButton("System Power")
        self.system_power_dialog.setMinimumWidth(140)
        self.system_power_dialog.setMinimumHeight(50)
        self.system_power_dialog.setStyleSheet("""
            QPushButton {
                font-size: 12px;
                font-weight: bold;
                border-radius: 8px;
            }
        """)
        self.system_power_dialog.is_on = self.system_power.is_on
        self.system_power_dialog.clicked.connect(self._toggle_system_power_dialog)
        self.system_power_dialog.update_style()
        
        # Sensor Power Button
        self.sensor_power_dialog = PowerButton("Sensor Power")
        self.sensor_power_dialog.setMinimumWidth(140)
        self.sensor_power_dialog.setMinimumHeight(50)
        self.sensor_power_dialog.setStyleSheet("""
            QPushButton {
                font-size: 12px;
                font-weight: bold;
                border-radius: 8px;
            }
        """)
        self.sensor_power_dialog.is_on = self.sensor_power.is_on
        self.sensor_power_dialog.clicked.connect(self._toggle_sensor_power_dialog)
        self.sensor_power_dialog.update_style()
        
        power_btn_layout.addWidget(self.system_power_dialog)
        power_btn_layout.addWidget(self.sensor_power_dialog)
        power_layout.addLayout(power_btn_layout)
        
        power_frame.setLayout(power_layout)
        left_column.addWidget(power_frame)
        
        # Command Section
        cmd_frame = QFrame()
        cmd_frame.setStyleSheet("""
            QFrame {
                background-color: #2c3e50;
                border: 2px solid #3498db;
                border-radius: 10px;
                padding: 12px;
            }
        """)
        cmd_layout = QVBoxLayout()
        cmd_layout.setSpacing(8)
        
        cmd_title = QLabel("📝 COMMAND INTERFACE")
        cmd_title.setStyleSheet("font-size: 14px; font-weight: bold; color: #3498db;")
        cmd_layout.addWidget(cmd_title)
        
        cmd_label = QLabel("Enter Command:")
        cmd_label.setStyleSheet("font-size: 11px; color: #ecf0f1;")
        cmd_layout.addWidget(cmd_label)
        
        self.cmd_input_dialog = QTextEdit()
        self.cmd_input_dialog.setPlaceholderText("Type your command here...")
        self.cmd_input_dialog.setMaximumHeight(80)
        self.cmd_input_dialog.setStyleSheet("""
            QTextEdit {
                background-color: #1c252e;
                color: #ecf0f1;
                border: 1px solid #3498db;
                border-radius: 5px;
                padding: 8px;
                font-family: 'Consolas', 'Courier New', monospace;
                font-size: 11px;
            }
        """)
        cmd_layout.addWidget(self.cmd_input_dialog)
        
        # Send button
        send_btn = QPushButton("📤 SEND COMMAND")
        send_btn.setMaximumHeight(40)
        send_btn.setStyleSheet("""
            QPushButton {
                background-color: #3498db;
                color: white;
                border: none;
                border-radius: 6px;
                padding: 10px;
                font-weight: bold;
                font-size: 12px;
            }
            QPushButton:hover {
                background-color: #2980b9;
            }
            QPushButton:pressed {
                background-color: #1f618d;
            }
        """)
        send_btn.clicked.connect(lambda: self._send_command_dialog(dialog, self.cmd_input_dialog))
        cmd_layout.addWidget(send_btn)
        
        # Response display
        response_label_title = QLabel("Response:")
        response_label_title.setStyleSheet("font-size: 10px; color: #95a5a6; margin-top: 5px;")
        cmd_layout.addWidget(response_label_title)
        
        self.response_label_dialog = QLabel("Ready for commands...")
        self.response_label_dialog.setStyleSheet("""
            QLabel {
                background-color: #1c252e;
                border: 1px solid #3498db;
                border-radius: 5px;
                padding: 8px;
                color: #2ecc71;
                font-family: 'Consolas', 'Courier New', monospace;
                font-size: 10px;
                min-height: 35px;
            }
        """)
        self.response_label_dialog.setWordWrap(True)
        self.response_label_dialog.setAlignment(Qt.AlignmentFlag.AlignTop)
        cmd_layout.addWidget(self.response_label_dialog)
        
        cmd_frame.setLayout(cmd_layout)
        left_column.addWidget(cmd_frame)
        
        # Right Column: Sensor Readings
        right_column = QVBoxLayout()
        
        # Sensor Readings Section
        sensor_frame = QFrame()
        sensor_frame.setStyleSheet("""
            QFrame {
                background-color: #2c3e50;
                border: 2px solid #3498db;
                border-radius: 10px;
                padding: 12px;
            }
        """)
        sensor_layout = QVBoxLayout()
        sensor_layout.setSpacing(10)
        
        sensor_title = QLabel("📊 SENSOR READINGS")
        sensor_title.setStyleSheet("font-size: 14px; font-weight: bold; color: #3498db;")
        sensor_layout.addWidget(sensor_title)
        
        # Sensor readings grid
        sensor_grid = QGridLayout()
        sensor_grid.setSpacing(12)
        
        sensor_labels = [
            ("Altitude", "altitude_dialog"),
            ("Temperature", "temp_dialog"),
            ("Pressure", "pressure_dialog"),
            ("Humidity", "humidity_dialog")
        ]
        
        sensor_style = """
            QLabel {
                background-color: #1c252e;
                border: 1px solid #3498db;
                border-radius: 5px;
                padding: 12px;
                color: #ecf0f1;
                font-family: 'Consolas', 'Courier New', monospace;
                font-size: 13px;
                min-height: 50px;
                font-weight: bold;
            }
        """
        
        for i, (label_name, attr_name) in enumerate(sensor_labels):
            label = QLabel(f"{label_name}: -- ")
            label.setStyleSheet(sensor_style)
            label.setAlignment(Qt.AlignmentFlag.AlignCenter)
            setattr(self, attr_name, label)
            sensor_grid.addWidget(label, i // 2, i % 2)
        
        sensor_layout.addLayout(sensor_grid)
        
        # Sensor control buttons
        sensor_btn_layout = QHBoxLayout()
        sensor_btn_layout.setSpacing(10)
        
        refresh_btn_dialog = QPushButton("🔄 REFRESH")
        refresh_btn_dialog.setMaximumHeight(40)
        refresh_btn_dialog.setStyleSheet("""
            QPushButton {
                background-color: #27ae60;
                color: white;
                border: none;
                border-radius: 6px;
                padding: 10px;
                font-weight: bold;
                font-size: 12px;
            }
            QPushButton:hover {
                background-color: #229954;
            }
            QPushButton:pressed {
                background-color: #1e8449;
            }
        """)
        refresh_btn_dialog.clicked.connect(self.refresh_sensors)
        
        calibrate_btn_dialog = QPushButton("⚙️ CALIBRATE")
        calibrate_btn_dialog.setMaximumHeight(40)
        calibrate_btn_dialog.setStyleSheet("""
            QPushButton {
                background-color: #f39c12;
                color: white;
                border: none;
                border-radius: 6px;
                padding: 10px;
                font-weight: bold;
                font-size: 12px;
            }
            QPushButton:hover {
                background-color: #e67e22;
            }
            QPushButton:pressed {
                background-color: #d68910;
            }
        """)
        calibrate_btn_dialog.clicked.connect(self.calibrate_sensors)
        
        sensor_btn_layout.addWidget(refresh_btn_dialog)
        sensor_btn_layout.addWidget(calibrate_btn_dialog)
        sensor_layout.addLayout(sensor_btn_layout)
        
        sensor_frame.setLayout(sensor_layout)
        right_column.addWidget(sensor_frame)
        right_column.addStretch()
        
        # Add columns to main content
        main_content.addLayout(left_column, 1)
        main_content.addLayout(right_column, 1)
        
        # Create widget for main content
        content_widget = QWidget()
        content_widget.setLayout(main_content)
        dialog_layout.addWidget(content_widget, 1)
        
        # Close button
        close_btn = QPushButton("✕ CLOSE")
        close_btn.setMaximumHeight(35)
        close_btn.setStyleSheet("""
            QPushButton {
                background-color: #e74c3c;
                color: white;
                border: none;
                border-radius: 6px;
                padding: 8px;
                font-weight: bold;
                font-size: 12px;
            }
            QPushButton:hover {
                background-color: #c0392b;
            }
        """)
        close_btn.clicked.connect(dialog.close)
        dialog_layout.addWidget(close_btn)
        
        dialog.setLayout(dialog_layout)
        dialog.exec()

    def _create_control_panel(self):
        """Create the control panel with power buttons and command interface"""
        panel = QFrame()
        panel.setStyleSheet("""
            QFrame {
                background-color: #e8f4f8;
                border: 2px solid #3498db;
                border-radius: 13px;
                padding: 10px;
            }
        """)
        layout = QVBoxLayout()
        layout.setSpacing(8)
        
        # Title
        title = QLabel("🚀 CONTROL PANEL")
        title.setStyleSheet("font-weight: bold; font-size: 14px; color: #2980b9; background: transparent; border: none;")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(title)
        
        # Power controls
        power_layout = QHBoxLayout()
        self.system_power = PowerButton("System")
        self.system_power.clicked.connect(self.toggle_system_power)
        self.sensor_power = PowerButton("Sensors")
        self.sensor_power.clicked.connect(self.toggle_sensor_power)
        power_layout.addWidget(self.system_power)
        power_layout.addWidget(self.sensor_power)
        layout.addLayout(power_layout)
        
        # Command section
        cmd_label = QLabel("Command:")
        cmd_label.setStyleSheet("background: transparent; border: none; font-size: 11px; font-weight: bold;")
        layout.addWidget(cmd_label)
        
        self.cmd_input = QTextEdit()
        self.cmd_input.setPlaceholderText("Enter command...")
        self.cmd_input.setMaximumHeight(60)
        self.cmd_input.setStyleSheet("""
            QTextEdit {
                background-color: white;
                border: 1px solid #bdbdbd;
                border-radius: 6px;
                padding: 5px;
                font-family: Consolas;
                font-size: 11px;
            }
        """)
        layout.addWidget(self.cmd_input)
        
        # Send button
        self.send_btn = QPushButton("📤 Send Command")
        self.send_btn.setStyleSheet("""
            QPushButton {
                background-color: #3498db;
                color: white;
                border: none;
                border-radius: 6px;
                padding: 8px;
                font-weight: bold;
                font-size: 11px;
            }
            QPushButton:hover {
                background-color: #2980b9;
            }
        """)
        self.send_btn.clicked.connect(self.send_command)
        layout.addWidget(self.send_btn)
        
        # Response label
        self.response_label = QLabel("Response: Ready")
        self.response_label.setStyleSheet("""
            background-color: white;
            border: 1px solid #bdbdbd;
            border-radius: 6px;
            padding: 6px;
            font-size: 10px;
            color: #555;
        """)
        self.response_label.setWordWrap(True)
        layout.addWidget(self.response_label)
        
        # Sensor Readings Section
        sensor_title = QLabel("📊 SENSOR READINGS")
        sensor_title.setStyleSheet("font-weight: bold; font-size: 12px; color: #2980b9; background: transparent; border: none; margin-top: 10px;")
        sensor_title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(sensor_title)
        
        # Sensor display widgets
        self.altitude_label = QLabel("Altitude: -- m")
        self.temp_label = QLabel("Temperature: -- °C")
        self.pressure_label = QLabel("Pressure: -- hPa")
        self.humidity_label = QLabel("Humidity: -- %")
        
        sensor_style = """
            QLabel {
                background-color: white;
                border: 1px solid #bdbdbd;
                border-radius: 6px;
                padding: 6px;
                font-size: 10px;
                font-family: Consolas;
                color: #333;
            }
        """
        
        self.altitude_label.setStyleSheet(sensor_style)
        self.temp_label.setStyleSheet(sensor_style)
        self.pressure_label.setStyleSheet(sensor_style)
        self.humidity_label.setStyleSheet(sensor_style)
        
        layout.addWidget(self.altitude_label)
        layout.addWidget(self.temp_label)
        layout.addWidget(self.pressure_label)
        layout.addWidget(self.humidity_label)
        
        # Sensor control buttons
        button_layout = QHBoxLayout()
        
        self.refresh_btn = QPushButton("🔄 Refresh")
        self.refresh_btn.setMaximumWidth(120)
        self.refresh_btn.setStyleSheet("""
            QPushButton {
                background-color: #27ae60;
                color: white;
                border: none;
                border-radius: 6px;
                padding: 6px;
                font-weight: bold;
                font-size: 10px;
            }
            QPushButton:hover {
                background-color: #229954;
            }
        """)
        self.refresh_btn.clicked.connect(self.refresh_sensors)
        
        self.calibrate_btn = QPushButton("⚙️ Calibrate")
        self.calibrate_btn.setMaximumWidth(120)
        self.calibrate_btn.setStyleSheet("""
            QPushButton {
                background-color: #f39c12;
                color: white;
                border: none;
                border-radius: 6px;
                padding: 6px;
                font-weight: bold;
                font-size: 10px;
            }
            QPushButton:hover {
                background-color: #e67e22;
            }
        """)
        self.calibrate_btn.clicked.connect(self.calibrate_sensors)
        
        button_layout.addWidget(self.refresh_btn)
        button_layout.addWidget(self.calibrate_btn)
        layout.addLayout(button_layout)
        
        panel.setLayout(layout)
        return panel

    def toggle_system_power(self):
        """Toggle system power ON/OFF and send command to CanSat"""
        self.system_power.is_on = not self.system_power.is_on
        self.system_power.setText("System ON" if self.system_power.is_on else "System OFF")
        self.system_power.update_style()
        status = "activated" if self.system_power.is_on else "deactivated"
        
        # Send command to CanSat via XBee
        if self.xbee_manager and self.xbee_manager.is_connected():
            cmd = "SYS_PWR_ON" if self.system_power.is_on else "SYS_PWR_OFF"
            success = self.xbee_manager.send_command(cmd)
            if success:
                self.response_label.setText(f"✅ System power {status}")
                print(f"📡 Command sent to CanSat: {cmd}")
            else:
                self.response_label.setText(f"⚠️ Command failed: System power {status}")
                print(f"❌ Failed to send command: {cmd}")
        else:
            self.response_label.setText(f"⚠️ System power {status} (XBee not connected)")
        
        # Update connection status display (for UI feedback only)
        if self.system_power.is_on:
            self.lbl_conn.setText("SYSTEM ON")
            self.lbl_conn.setStyleSheet(
                "background:#fafbfa; border:1.2px solid #cbcbcb; border-radius:8px; "
                "font-family:Consolas; font-size:15px; padding:6px 8px; color:#27ae60; font-weight:bold;"
            )
        else:
            self.lbl_conn.setText("SYSTEM OFF")
            self.lbl_conn.setStyleSheet(
                "background:#fafbfa; border:1.2px solid #cbcbcb; border-radius:8px; "
                "font-family:Consolas; font-size:15px; padding:6px 8px; color:#d63031; font-weight:bold;"
            )

    def toggle_sensor_power(self):
        """Toggle sensor power ON/OFF and send command to CanSat"""
        self.sensor_power.is_on = not self.sensor_power.is_on
        self.sensor_power.setText("Sensors ON" if self.sensor_power.is_on else "Sensors OFF")
        self.sensor_power.update_style()
        status = "activated" if self.sensor_power.is_on else "deactivated"
        
        # Send command to CanSat via XBee
        if self.xbee_manager and self.xbee_manager.is_connected():
            cmd = "SENSOR_PWR_ON" if self.sensor_power.is_on else "SENSOR_PWR_OFF"
            success = self.xbee_manager.send_command(cmd)
            if success:
                self.response_label.setText(f"✅ Sensor power {status}")
                print(f"📡 Command sent to CanSat: {cmd}")
            else:
                self.response_label.setText(f"⚠️ Command failed: Sensor power {status}")
                print(f"❌ Failed to send command: {cmd}")
        else:
            self.response_label.setText(f"⚠️ Sensor power {status} (XBee not connected)")

    def send_command(self):
        """Send command through XBee to CanSat"""
        cmd = self.cmd_input.toPlainText().strip()
        if not cmd:
            self.response_label.setText("Response: ERROR - Empty command")
            self.response_label.setStyleSheet("""
                background-color: #ffebee;
                border: 1px solid #ef5350;
                border-radius: 6px;
                padding: 6px;
                font-size: 10px;
                color: #c62828;
                font-weight: bold;
            """)
            return
        
        if not self.system_power.is_on:
            self.response_label.setText("Response: ERROR - System power is OFF")
            self.response_label.setStyleSheet("""
                background-color: #ffebee;
                border: 1px solid #ef5350;
                border-radius: 6px;
                padding: 6px;
                font-size: 10px;
                color: #c62828;
                font-weight: bold;
            """)
            return
        
        # Check if XBee is connected
        if not self.xbee_manager or not self.xbee_manager.is_connected():
            self.response_label.setText("Response: ERROR - XBee not connected")
            self.response_label.setStyleSheet("""
                background-color: #fff3e0;
                border: 1px solid #ff9800;
                border-radius: 6px;
                padding: 6px;
                font-size: 10px;
                color: #ef6c00;
                font-weight: bold;
            """)
            return
        
        # Send command via XBee
        try:
            success = self.xbee_manager.send_command(cmd)
            if success:
                self.response_label.setText(f"✅ Command '{cmd}' sent to CanSat")
                self.response_label.setStyleSheet("""
                    background-color: #e8f5e9;
                    border: 1px solid #66bb6a;
                    border-radius: 6px;
                    padding: 6px;
                    font-size: 10px;
                    color: #2e7d32;
                    font-weight: bold;
                """)
                print(f"📡 Command sent to CanSat: {cmd}")
            else:
                self.response_label.setText(f"❌ Failed to send command '{cmd}'")
                self.response_label.setStyleSheet("""
                    background-color: #ffebee;
                    border: 1px solid #ef5350;
                    border-radius: 6px;
                    padding: 6px;
                    font-size: 10px;
                    color: #c62828;
                    font-weight: bold;
                """)
                print(f"❌ Failed to send command: {cmd}")
        except Exception as e:
            self.response_label.setText(f"ERROR: {str(e)}")
            self.response_label.setStyleSheet("""
                background-color: #ffebee;
                border: 1px solid #ef5350;
                border-radius: 6px;
                padding: 6px;
                font-size: 10px;
                color: #c62828;
                font-weight: bold;
            """)
            print(f"❌ Exception sending command: {e}")
        
        self.cmd_input.clear()

    def _keybox(self, text):
        lbl = QLabel(text)
        lbl.setStyleSheet(
            "background:#fafbfa; border:1.1px solid #cbcbcb; border-radius:8px; font-family:Consolas; font-size:13px; padding:5px 6px;"
        )
        return lbl

    def _valbox(self, text, color=None):
        lbl = QLabel(text)
        style = "background:#fafbfa; border:1.2px solid #cbcbcb; border-radius:8px; font-family:Consolas; font-size:13px; padding:5px 6px;"
        if color: style += f"color:{color}; font-weight:bold;"
        lbl.setStyleSheet(style)
        lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        return lbl

    def update_telemetry(self, row):
        for i, (_, col) in enumerate(self.flight_keys):
            self.vals_flight[i].setText(str(row.get(col, "-")))
        for i, (_, col) in enumerate(self.sensor_keys):
            self.vals_sensor[i].setText(str(row.get(col, "-")))
        for i, (_, col) in enumerate(self.gps_keys):
            self.vals_gps[i].setText(str(row.get(col, "-")))
    
    def update_xbee_connection(self, connected, port_info=""):
        """Update connection status for XBee"""
        self.xbee_connected = connected
        self.current_port = port_info
        
        if connected:
            # Show connection status with COM port
            if port_info:
                self.lbl_conn.setText(f"{port_info}")
            else:
                self.lbl_conn.setText("CONNECTED")
            self.lbl_conn.setStyleSheet(
                "background:#fafbfa; border:1.2px solid #cbcbcb; border-radius:8px; "
                "font-family:Consolas; font-size:14px; padding:6px 8px; "
                "color:#27ae60; font-weight:bold;"
            )
            
            # Start mission timer when connected
            self._start_mission_timer()
            
        else:
            self.lbl_conn.setText("DISCONNECTED")
            self.lbl_conn.setStyleSheet(
                "background:#fafbfa; border:1.2px solid #cbcbcb; border-radius:8px; "
                "font-family:Consolas; font-size:15px; padding:6px 8px; "
                "color:#d63031; font-weight:bold;"
            )
            
            # Stop mission timer when disconnected
            self._stop_mission_timer()
    
    def update_xbee_telemetry(self, data):
        """Update telemetry display with XBee data"""
        if data:
            self.packet_count += 1
            self.lbl_pack.setText(str(self.packet_count))
            
            # Log received parameters to console
            print(f"\n📡 Packet #{self.packet_count} - XBee Data Received:")
            print(f"   Parameters: {', '.join(data.keys())}")
            for key, value in data.items():
                if isinstance(value, (int, float)):
                    print(f"   • {key}: {value}")
                else:
                    print(f"   • {key}: {value}")
            
            # Mission timer runs independently, don't override with packet data
            # The timer shows elapsed time since connection started
            
            # Map XBee data to FLIGHT PANEL telemetry display
            # Flight panel fields: Altitude, Temperature, Pressure, Battery, Light
            flight_mapping = {
                'altitude': 0,           # Altitude (m)
                'temperature': 1,        # Temperature (°C)
                'pressure': 2,           # Pressure (Pa/hPa)
                'battery': 3,            # Battery (%)
                'light_intensity': 4,    # Light Intensity (lux)
                'light': 4,              # Alternative light field
            }
            
            for xbee_key, display_index in flight_mapping.items():
                if xbee_key in data and display_index < len(self.vals_flight):
                    value = data[xbee_key]
                    if isinstance(value, (int, float)):
                        # Format based on parameter type
                        if xbee_key == 'battery':  # Battery percentage
                            self.vals_flight[display_index].setText(f"{value:.0f}%")
                        elif xbee_key == 'temperature':  # Temperature
                            self.vals_flight[display_index].setText(f"{value:.1f}°C")
                        elif xbee_key == 'pressure':  # Pressure
                            self.vals_flight[display_index].setText(f"{value:.0f}")
                        elif xbee_key in ['light_intensity', 'light']:  # Light in lux
                            self.vals_flight[display_index].setText(f"{value:.0f}")
                        else:  # Altitude
                            self.vals_flight[display_index].setText(f"{value:.1f}")
                    else:
                        self.vals_flight[display_index].setText(str(value))
            
            # Map XBee data to SENSOR PANEL
            # Sensor panel fields: Acceleration, Comm
            sensor_mapping = {
                'acceleration': 0,       # Acceleration (m/s²)
                'signal_strength': 1,    # Comm (%)
            }
            
            for xbee_key, display_index in sensor_mapping.items():
                if xbee_key in data and display_index < len(self.vals_sensor):
                    value = data[xbee_key]
                    if isinstance(value, (int, float)):
                        if xbee_key == 'signal_strength':  # Comm percentage
                            self.vals_sensor[display_index].setText(f"{value:.0f}%")
                        elif xbee_key == 'acceleration':  # Acceleration
                            self.vals_sensor[display_index].setText(f"{value:.2f}")
                        else:
                            self.vals_sensor[display_index].setText(f"{value:.1f}")
                    else:
                        self.vals_sensor[display_index].setText(str(value))
            
            # Map XBee data to GPS PANEL telemetry display
            # GPS panel fields: GPS Alt, Latitude, Longitude, Velocity, Comm R
            gps_mapping = {
                'gps_altitude': 0,    # GPS Alt (m)
                'gps_alt': 0,         # Alternative GPS altitude field
                'gps_lat': 1,         # Latitude (degrees)
                'latitude': 1,        # Alternative latitude field
                'gps_lon': 2,         # Longitude (degrees)
                'longitude': 2,       # Alternative longitude field
                'velocity': 3,        # Velocity (m/s)
                'gps_velocity': 3,    # Alternative velocity field
                'comm_redundant': 4,  # Comm Redundant (%)
                'signal_redundant': 4 # Alternative redundant signal field
            }
            
            # Track which GPS fields have been updated (prefer gps_* over generic names)
            gps_updated = [False] * len(self.vals_gps)
            
            for xbee_key, display_index in gps_mapping.items():
                if xbee_key in data and display_index < len(self.vals_gps) and not gps_updated[display_index]:
                    value = data[xbee_key]
                    if isinstance(value, (int, float)):
                        # Store GPS data for GPS dialog
                        if xbee_key in ['gps_lat', 'latitude']:
                            self.gps_latitude = value
                            self.vals_gps[display_index].setText(f"{value:.6f}°")
                        elif xbee_key in ['gps_lon', 'longitude']:
                            self.gps_longitude = value
                            self.vals_gps[display_index].setText(f"{value:.6f}°")
                        elif xbee_key in ['velocity', 'gps_velocity']:
                            self.gps_velocity = value
                            self.vals_gps[display_index].setText(f"{value:.2f}")
                        elif xbee_key in ['gps_altitude', 'gps_alt']:
                            self.gps_altitude = value
                            self.vals_gps[display_index].setText(f"{value:.1f}")
                        elif xbee_key in ['comm_redundant', 'signal_redundant']:
                            # Percentage values
                            self.vals_gps[display_index].setText(f"{value:.0f}%")
                        else:
                            self.vals_gps[display_index].setText(f"{value:.2f}")
                    else:
                        self.vals_gps[display_index].setText(str(value))
                    
                    gps_updated[display_index] = True
    
    def _start_mission_timer(self):
        """Start the mission timer"""
        import datetime
        self.mission_start_time = datetime.datetime.now()
        self.mission_elapsed_time = QTime(0, 0, 0)
        self.mission_timer.start(1000)  # Update every second
        print("🚀 Mission timer started")
    
    def _stop_mission_timer(self):
        """Stop the mission timer"""
        if self.mission_timer.isActive():
            self.mission_timer.stop()
        self.mission_start_time = None
        self.lbl_time.setText("00:00")
        self.packet_count = 0
        self.lbl_pack.setText("0")
        print("⏹️ Mission timer stopped")
    
    def _update_mission_timer(self):
        """Update the mission timer display"""
        if self.mission_start_time:
            self.mission_elapsed_time = self.mission_elapsed_time.addSecs(1)
            time_str = self.mission_elapsed_time.toString("mm:ss")
            self.lbl_time.setText(time_str)
    
    def refresh_sensors(self):
        """Refresh sensor readings by requesting data from CanSat"""
        if not self.sensor_power.is_on:
            self.response_label.setText("Response: Sensors are powered OFF")
            return
        
        # Send refresh command to CanSat via XBee
        if self.xbee_manager and self.xbee_manager.is_connected():
            cmd = "REFRESH_SENSORS"
            success = self.xbee_manager.send_command(cmd)
            if success:
                self.response_label.setText("✅ Sensor refresh requested")
                print(f"📡 Command sent to CanSat: {cmd}")
            else:
                self.response_label.setText("❌ Failed to refresh sensors")
                print(f"❌ Failed to send command: {cmd}")
        else:
            self.response_label.setText("⚠️ XBee not connected")
        
        print("🔄 Sensor readings refresh requested")
    
    def calibrate_sensors(self):
        """Calibrate sensors on CanSat"""
        if not self.sensor_power.is_on:
            self.response_label.setText("Response: Sensors are powered OFF")
            return
        
        # Send calibration command to CanSat via XBee
        if self.xbee_manager and self.xbee_manager.is_connected():
            cmd = "CALIBRATE_SENSORS"
            success = self.xbee_manager.send_command(cmd)
            if success:
                self.response_label.setText("✅ Calibration command sent")
                print(f"📡 Command sent to CanSat: {cmd}")
            else:
                self.response_label.setText("❌ Failed to calibrate sensors")
                print(f"❌ Failed to send command: {cmd}")
        else:
            self.response_label.setText("⚠️ XBee not connected")
        
        print("⚙️ Sensor calibration requested")
    
    def _toggle_system_power_dialog(self):
        """Toggle system power in dialog"""
        self.system_power_dialog.is_on = not self.system_power_dialog.is_on
        self.system_power_dialog.setText("System ON" if self.system_power_dialog.is_on else "System OFF")
        self.system_power_dialog.update_style()
        
        # Sync with main control panel
        self.system_power.is_on = self.system_power_dialog.is_on
        self.system_power.setText(self.system_power_dialog.text())
        self.system_power.update_style()
        
        status = "activated" if self.system_power_dialog.is_on else "deactivated"
        self.response_label_dialog.setText(f"Response: System power {status}")
        self.response_label.setText(f"Response: System power {status}")
    
    def _toggle_sensor_power_dialog(self):
        """Toggle sensor power in dialog"""
        self.sensor_power_dialog.is_on = not self.sensor_power_dialog.is_on
        self.sensor_power_dialog.setText("Sensors ON" if self.sensor_power_dialog.is_on else "Sensors OFF")
        self.sensor_power_dialog.update_style()
        
        # Sync with main control panel
        self.sensor_power.is_on = self.sensor_power_dialog.is_on
        self.sensor_power.setText(self.sensor_power_dialog.text())
        self.sensor_power.update_style()
        
        status = "activated" if self.sensor_power_dialog.is_on else "deactivated"
        self.response_label_dialog.setText(f"Response: Sensor power {status}")
        self.response_label.setText(f"Response: Sensor power {status}")
    
    def _send_command_dialog(self, dialog, cmd_input):
        """Send command from dialog"""
        cmd = cmd_input.toPlainText().strip()
        if cmd:
            if self.system_power_dialog.is_on:
                self.response_label_dialog.setText(f"Response: Command '{cmd}' sent successfully")
                self.response_label.setText(f"Response: Command '{cmd}' sent successfully")
            else:
                self.response_label_dialog.setText("Response: ERROR - System power is OFF")
                self.response_label.setText("Response: ERROR - System power is OFF")
            cmd_input.clear()
        else:
            self.response_label_dialog.setText("Response: ERROR - Empty command")
            self.response_label.setText("Response: ERROR - Empty command")
    
    def _show_mission_logs_dialog(self):
        """Show Mission Logs dialog in full-scale"""
        if LogDialog is None:
            print("❌ LogDialog is not available")
            return
        
        # Create and show the log dialog with full-scale size
        log_dialog = LogDialog(self)
        log_dialog.setGeometry(100, 50, 1400, 850)  # Same size as control panel
        log_dialog.exec()
        print("📋 Mission Logs dialog opened")
    
    def _show_csv_viewer_dialog(self):
        """Show CSV Viewer dialog in full-scale"""
        if CSVDialog is None:
            print("❌ CSVDialog is not available")
            return
        
        # Create and show the CSV dialog with full-scale size
        csv_dialog = CSVDialog(self)
        csv_dialog.setGeometry(100, 50, 1400, 850)  # Same size as control panel
        
        # Try to connect CSV data loaded signal to parent's plot tab if available
        try:
            parent = self.parent()
            while parent is not None:
                if hasattr(parent, 'plot_tab') and hasattr(parent, 'switch_to_plotting_tab'):
                    csv_dialog.csv_data_loaded.connect(parent.plot_tab.start_csv_simulation)
                    csv_dialog.csv_data_loaded.connect(parent.switch_to_plotting_tab)
                    break
                parent = parent.parent()
        except Exception as e:
            print(f"Could not connect CSV signals: {e}")
        
        csv_dialog.exec()
        print("📊 CSV Viewer dialog opened")
    
    def _show_gps_dialog(self):
        """Show GPS Tracking dialog in full-scale"""
        if GPSDialog is None:
            print("❌ GPSDialog is not available")
            return
        
        # Create and show the GPS dialog with full-scale size
        gps_dialog = GPSDialog(self)
        gps_dialog.setGeometry(100, 50, 1400, 850)  # Same size as control panel
        gps_dialog.exec()
        print("🗺️ GPS Tracking dialog opened")
    

