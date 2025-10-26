from PyQt6.QtWidgets import (
    QMainWindow, QTabWidget, QLabel, QHBoxLayout, QWidget,
    QVBoxLayout, QFrame, QPushButton, QScrollArea, QSizePolicy, QMessageBox
)
from PyQt6.QtGui import QFont
from PyQt6.QtCore import Qt, QTimer, QTime
import os

# --- Make sure these imports are correct and the files exist ---
from telemetry1 import TelemetryPanel
from mission_stagebar import MissionStageBar
from tabs.plottab import PlotTab
from tabs.csv_dialog import CSVDialog
from tabs.log_dialog import LogDialog
from data_logger import DataLogger
from xbee_dialog import InputSourceDialog, XBeeConnectionDialog
from utils import safe_pixmap


class DashboardWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("RUDRA GROUND STATION")
        # Set minimum size and default size, but allow resizing
        self.setMinimumSize(1200, 700)
        self.resize(1600, 900)  # Default size
        self.setStyleSheet("""
            QMainWindow {
                background-color: #1c252e;
            }
            QFrame#TopBar {
                background-color: #222b33;
                border-radius: 15px;
                margin: 10px;
                padding: 5px 15px;
            }
            QLabel#TitleLabel {
                font-size: 20px;
                font-weight: bold;
            }
            QLabel#TimerLabel {
                color: #5dade2;
                background-color: #2c3e50;
                padding: 8px 18px;
                border-radius: 15px;
                font-size: 14px;
            }
            QPushButton {
                color: white;
                padding: 10px 20px;
                border: none;
                border-radius: 15px;
                font-size: 13px;
                font-weight: bold;
            }
            QPushButton#BackButton { background-color: #f39c12; }
            QPushButton#BackButton:hover { background-color: #d48c10; }
            QTabWidget::pane {
                border: 2px solid #2c3e50;
                border-top: 4px solid #5dade2;
                background-color: #222b33;
                border-radius: 8px;
            }
            QTabBar::tab {
                background: qlineargradient(x1: 0, y1: 0, x2: 0, y2: 1,
                    stop: 0 #34495e, stop: 1 #2c3e50);
                color: #ecf0f1;
                padding: 15px 30px;
                border-top-left-radius: 10px;
                border-top-right-radius: 10px;
                font-size: 14px;
                font-weight: bold;
                margin-right: 2px;
                border: 1px solid #34495e;
            }
            QTabBar::tab:selected {
                background: qlineargradient(x1: 0, y1: 0, x2: 0, y2: 1,
                    stop: 0 #5dade2, stop: 1 #3498db);
                color: white;
                border-bottom: none;
            }
            QTabBar::tab:hover {
                background: qlineargradient(x1: 0, y1: 0, x2: 0, y2: 1,
                    stop: 0 #4a6fa5, stop: 1 #34495e);
            }
            QTabBar::tab:selected:hover {
                background: qlineargradient(x1: 0, y1: 0, x2: 0, y2: 1,
                    stop: 0 #79c0ff, stop: 1 #58a6ff);
            }
        """)
        self.init_ui()

    def init_ui(self):
        # Initialize data logger for CSV storage
        self.data_logger = DataLogger("sensor_data.csv")
        
        self.telemetry_panel = TelemetryPanel()
        self.stage_bar = MissionStageBar()
        
        # XBee manager for telemetry
        self.xbee_manager = None

        # --- Top Bar ---
        top_bar = QFrame()
        top_bar.setObjectName("TopBar")
        top_bar.setMinimumHeight(110)
        top_bar.setMaximumHeight(130)
        top_layout = QHBoxLayout()
        top_layout.setContentsMargins(20, 10, 20, 10)
        top_layout.setSpacing(20)

        # RUDRA logo (safe) - proper scaling for the new logo image
        rudra_logo = QLabel()
        rudra_pixmap = safe_pixmap(os.path.join(os.path.dirname(__file__), "assets", "astra_logo.png"), 90, 90)
        if rudra_pixmap:
            rudra_logo.setPixmap(rudra_pixmap)
            rudra_logo.setScaledContents(False)
            rudra_logo.setFixedSize(rudra_pixmap.size())
            rudra_logo.setAlignment(Qt.AlignmentFlag.AlignCenter)
        else:
            # Fallback if logo not found
            rudra_logo.setText("⭐")
            rudra_logo.setStyleSheet("font-size: 48px;")
            rudra_logo.setFixedSize(90, 90)
            rudra_logo.setAlignment(Qt.AlignmentFlag.AlignCenter)

        # Title with RUDRA logo centered
        title_container = QHBoxLayout()
        title_container.setSpacing(15)
        
        # Add stretch before to center the content
        title_container.addStretch()
        
        title = QLabel(" RUDRA GROUND STATION ")
        title.setObjectName("TitleLabel")
        title.setFont(QFont("Segoe UI", 24, QFont.Weight.Bold))
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        title_container.addWidget(title)
        title_container.addWidget(rudra_logo)
        
        # Add stretch after to center the content
        title_container.addStretch()

        # Mission Timer with styling
        self.timer_label = QLabel("Mission Time: 00:00")
        self.timer_label.setObjectName("TimerLabel")
        self.timer_label.setFont(QFont("Segoe UI", 12))
        self.mission_timer = QTimer()
        self.mission_time = QTime(0, 0, 0)
        self.mission_timer.timeout.connect(self.update_mission_time)
        self.mission_timer.start(1000)

        title_widget = QWidget()
        title_widget.setLayout(title_container)
        top_layout.addWidget(title_widget)

        top_layout.addSpacing(30)
        top_layout.addWidget(self.timer_label)
        top_layout.addStretch()

        # XBee Connection button
        self.xbee_btn = QPushButton("CONNECT")
        self.xbee_btn.setObjectName("CONNECT Button")
        self.xbee_btn.setSizePolicy(QSizePolicy.Policy.Fixed, QSizePolicy.Policy.Fixed)
        self.xbee_btn.setStyleSheet("""
            QPushButton {
                background: #f2f3f5;
                border: 1.7px solid #b5b9be;
                border-radius: 9px;
                padding: 10px 22px;
                color: #222;
                font-weight: bold;
                font-size: 14px;
            }
            QPushButton:hover { background: #d6dae0; }
        """)
        self.xbee_btn.clicked.connect(self.show_xbee_dialog)
        top_layout.addWidget(self.xbee_btn)

        # Back button
        self.back_btn = QPushButton("🏠 Back")
        self.back_btn.setObjectName("BackButton")
        self.back_btn.setSizePolicy(QSizePolicy.Policy.Fixed, QSizePolicy.Policy.Fixed)
        self.back_btn.setStyleSheet("""
            QPushButton {
                background: #f2f3f5;
                border: 1.7px solid #b5b9be;
                border-radius: 9px;
                padding: 10px 22px;
                color: #222;
                font-weight: bold;
                font-size: 14px;
            }
            QPushButton:hover { background: #d6dae0; }
        """)
        self.back_btn.clicked.connect(self.go_back_to_login)
        top_layout.addWidget(self.back_btn)

        top_bar.setLayout(top_layout)

        # --- Tabbed Interface ---
        self.tabs = QTabWidget()
        self.tabs.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
        
        # Create tabs and store reference to PlotTab
        self.plot_tab = PlotTab()
        self.tabs.addTab(self.plot_tab, "📊 Plotting")

        # Main content area
        main_content_layout = QVBoxLayout()
        main_content_layout.setSpacing(10)
        main_content_layout.setContentsMargins(5, 5, 5, 5)
        main_content_layout.addWidget(top_bar, 0)  # Don't stretch
        main_content_layout.addWidget(self.tabs, 1)  # Stretch to fill space
        main_content_layout.addWidget(self.stage_bar, 0)  # Don't stretch

        main_content_widget = QWidget()
        main_content_widget.setLayout(main_content_layout)

        scroll_area = QScrollArea()
        scroll_area.setWidgetResizable(True)
        scroll_area.setWidget(main_content_widget)
        scroll_area.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
        scroll_area.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)

        # Main container with proper stretch factors
        container_layout = QHBoxLayout()
        container_layout.setSpacing(5)
        container_layout.setContentsMargins(5, 5, 5, 5)
        
        # Telemetry panel should maintain its width but allow main content to grow
        container_layout.addWidget(self.telemetry_panel, 0)  # Don't stretch
        container_layout.addWidget(scroll_area, 1)  # Stretch to fill available space

        central_widget = QWidget()
        central_widget.setLayout(container_layout)
        self.setCentralWidget(central_widget)

    def update_mission_time(self):
        self.mission_time = self.mission_time.addSecs(1)
        self.timer_label.setText(f"Mission Time: {self.mission_time.toString('mm:ss')}")

    def show_xbee_dialog(self):
        """Show input source selection dialog first, then XBee connection dialog"""
        # Show input source dialog
        input_dialog = InputSourceDialog(self)
        input_dialog.input_source_selected.connect(self.handle_input_source)
        input_dialog.exec()
    
    def handle_input_source(self, source_type, source_data):
        """Handle the selected input source"""
        if source_type == "csv":
            # CSV file selected - load, commit, and start playback simulation
            print(f"📄 CSV file selected: {source_data}")
            
            try:
                import pandas as pd
                
                # Read the CSV file
                df = pd.read_csv(source_data)
                print(f"📊 CSV loaded: {len(df)} rows")
                
                # Commit CSV to data logger
                if self.data_logger:
                    success = self.data_logger.import_csv_file(source_data)
                    if success:
                        print(f"✅ CSV data committed to logger: {self.data_logger.csv_filename}")
                    else:
                        print("⚠️ Failed to commit CSV to logger")
                
                # Start CSV playback simulation in telemetry panel
                self.start_csv_playback(df, source_data)
                
                # Also load in plot tab for visualization
                self.plot_tab.start_csv_simulation(df)
                
                # Switch to plotting tab to show visualization
                self.switch_to_plotting_tab()
                
                # Show success message
                QMessageBox.information(
                    self,
                    "CSV Data Loaded",
                    f"✅ CSV file loaded successfully!\n\n"
                    f"📁 File: {os.path.basename(source_data)}\n"
                    f"📊 Records: {len(df)}\n"
                    f"💾 Data committed to logger\n"
                    f"📡 Telemetry playback started\n\n"
                    f"The telemetry panel will display data based on timestamps."
                )
                
            except Exception as e:
                print(f"❌ Error loading CSV: {e}")
                QMessageBox.critical(
                    self,
                    "CSV Load Error",
                    f"Failed to load CSV file:\n{str(e)}"
                )
            
        elif source_type == "xbee_wired":
            # XBee wired connection with channel config
            channel_config = source_data if isinstance(source_data, dict) else {}
            if channel_config:
                channel = channel_config.get('channel', 0x0B)
                pan_id = channel_config.get('pan_id', '0x1234')
                baudrate = channel_config.get('baudrate', 9600)
                print(f"🔌 XBee Wired - Channel: 0x{channel:02X}, PAN ID: {pan_id}, Baudrate: {baudrate}")
            else:
                print("🔌 XBee Wired connection selected")
            
            # Open XBee connection dialog with channel config
            xbee_dialog = XBeeConnectionDialog(self, channel_config=channel_config)
            xbee_dialog.connection_established.connect(self.on_xbee_connected)
            xbee_dialog.exec()
            
        elif source_type == "xbee_serial":
            # XBee serial/COM port with channel config
            port = None
            channel_config = {}
            
            if isinstance(source_data, dict):
                port = source_data.get('port', '')
                channel_config = source_data
                channel = source_data.get('channel', 0x0B)
                pan_id = source_data.get('pan_id', '0x1234')
                baudrate = source_data.get('baudrate', 9600)
                print(f"📡 XBee Serial - Port: {port}, Channel: 0x{channel:02X}, PAN ID: {pan_id}, Baudrate: {baudrate}")
            else:
                port = source_data if source_data else ''
                print(f"📡 XBee Serial selected: {port}")
            
            # Open XBee connection dialog with pre-selected port and channel config
            xbee_dialog = XBeeConnectionDialog(self, channel_config=channel_config)
            
            # Pre-select the port and baudrate if available
            if port:
                index = xbee_dialog.port_combo.findText(port)
                if index >= 0:
                    xbee_dialog.port_combo.setCurrentIndex(index)
            
            if channel_config.get('baudrate'):
                baudrate_str = str(channel_config['baudrate'])
                index = xbee_dialog.baudrate_combo.findText(baudrate_str)
                if index >= 0:
                    xbee_dialog.baudrate_combo.setCurrentIndex(index)
            
            xbee_dialog.connection_established.connect(self.on_xbee_connected)
            xbee_dialog.exec()
    
    def show_csv_dialog(self):
        csv_dialog = CSVDialog(self)
        # Connect CSV data loaded signal to plot tab simulation
        csv_dialog.csv_data_loaded.connect(self.plot_tab.start_csv_simulation)
        csv_dialog.csv_data_loaded.connect(self.switch_to_plotting_tab)
        csv_dialog.exec()
    
    def switch_to_plotting_tab(self):
        """Switch to plotting tab when CSV data is loaded"""
        self.tabs.setCurrentIndex(0)  # Switch to plotting tab (index 0)
        print("📊 Switched to plotting tab - CSV data loaded")
    
    def start_csv_playback(self, df, csv_path):
        """Start CSV data playback simulation in telemetry panel"""
        try:
            # Stop any existing CSV playback timer
            if hasattr(self, 'csv_playback_timer'):
                self.csv_playback_timer.stop()
            
            # Store CSV data for playback
            self.csv_playback_data = df
            self.csv_playback_index = 0
            self.csv_path = csv_path
            
            # Check if CSV has timestamp column for time-based playback
            timestamp_cols = [col for col in df.columns if 'time' in col.lower() or 'timestamp' in col.lower()]
            self.csv_has_timestamps = len(timestamp_cols) > 0
            
            if self.csv_has_timestamps:
                print(f"⏰ Timestamp column detected: {timestamp_cols[0]}")
            
            # Update telemetry panel to show CSV mode
            self.telemetry_panel.lbl_conn.setText("CSV PLAYBACK")
            self.telemetry_panel.lbl_conn.setStyleSheet(
                "background:#fafbfa; border:1.2px solid #cbcbcb; border-radius:8px; "
                "font-family:Consolas; font-size:14px; padding:6px 8px; "
                "color:#3498db; font-weight:bold;"
            )
            
            # Reset packet count
            self.telemetry_panel.packet_count = 0
            self.telemetry_panel.lbl_pack.setText("0")
            
            # Create timer for CSV playback
            self.csv_playback_timer = QTimer()
            self.csv_playback_timer.timeout.connect(self._update_csv_playback)
            
            # Start playback - update every 1 second (adjust as needed)
            # If timestamps are available, they will control actual timing
            self.csv_playback_timer.start(1000)  # 1 second interval
            
            print(f"🎬 CSV playback started: {len(df)} records")
            print(f"📊 Columns: {', '.join(df.columns.tolist()[:10])}")
            
        except Exception as e:
            print(f"❌ Error starting CSV playback: {e}")
    
    def _update_csv_playback(self):
        """Update telemetry panel with next CSV row"""
        try:
            if self.csv_playback_index >= len(self.csv_playback_data):
                # Playback finished
                self.csv_playback_timer.stop()
                print("🎬 CSV playback completed")
                
                # Update status
                self.telemetry_panel.lbl_conn.setText("CSV PLAYBACK COMPLETE")
                self.telemetry_panel.lbl_conn.setStyleSheet(
                    "background:#fafbfa; border:1.2px solid #cbcbcb; border-radius:8px; "
                    "font-family:Consolas; font-size:14px; padding:6px 8px; "
                    "color:#27ae60; font-weight:bold;"
                )
                return
            
            # Get current row
            row = self.csv_playback_data.iloc[self.csv_playback_index]
            
            # Convert row to dictionary for telemetry update
            row_dict = row.to_dict()
            
            # Update telemetry panel
            self.telemetry_panel.update_telemetry(row_dict)
            
            # Update XBee telemetry method for additional processing
            self.telemetry_panel.update_xbee_telemetry(row_dict)
            
            # Log data if logger is active (data is already in CSV, so skip re-logging)
            # if self.data_logger and self.data_logger.is_logging:
            #     self.data_logger.log_xbee_data(row_dict)
            
            # Update packet count
            self.telemetry_panel.packet_count = self.csv_playback_index + 1
            self.telemetry_panel.lbl_pack.setText(str(self.telemetry_panel.packet_count))
            
            # Move to next row
            self.csv_playback_index += 1
            
            # Print progress every 10 records
            if self.csv_playback_index % 10 == 0:
                print(f"📊 CSV playback: {self.csv_playback_index}/{len(self.csv_playback_data)}")
            
        except Exception as e:
            print(f"❌ Error in CSV playback: {e}")
            self.csv_playback_timer.stop()
    
    def show_log_dialog(self):
        log_dialog = LogDialog(self)
        log_dialog.exec()
    
    def on_xbee_connected(self, xbee_manager):
        """Handle XBee connection established"""
        self.xbee_manager = xbee_manager
        
        # Pass XBee manager to telemetry panel for command sending
        self.telemetry_panel.xbee_manager = xbee_manager
        
        # Connect XBee signals to dashboard updates
        self.xbee_manager.connection_status_changed.connect(self.on_xbee_status_changed)
        self.xbee_manager.telemetry_updated.connect(self.on_telemetry_received)
        
        print("📡 XBee connected to dashboard")
        print("🎮 Control panel ready - commands can be sent to CanSat")
    
    def on_xbee_status_changed(self, connected, port_info):
        """Handle XBee connection status changes"""
        # Update telemetry panel connection status
        self.telemetry_panel.update_xbee_connection(connected, port_info)
        
        # Update plot tab mode
        if connected:
            self.plot_tab.start_xbee_mode(port_info)
            # Start data logging when XBee connects
            self.data_logger.start()
            print("📝 Data logging started - XBee connected")
        else:
            self.plot_tab.stop_xbee_mode()
            # Stop data logging when XBee disconnects
            self.data_logger.stop()
            print("📝 Data logging stopped - XBee disconnected")
    
    def on_telemetry_received(self, telemetry_data):
        """Handle received telemetry data from XBee"""
        # Log data to CSV file
        self.data_logger.log_xbee_data(telemetry_data)
        
        # Update telemetry panel with new data
        self.telemetry_panel.update_xbee_telemetry(telemetry_data)
        
        # Update plot tab with new data
        self.plot_tab.update_xbee_data(telemetry_data)

    def go_back_to_login(self):
        # Disconnect XBee before closing
        if self.xbee_manager and self.xbee_manager.is_connected():
            self.xbee_manager.disconnect()
        
        # You need to import LoginWindow
        # Make sure 'control.py' is in the same directory or on your PYTHONPATH
        try:
            from control import LoginWindow
            self.login_window = LoginWindow()
            self.login_window.show()
            self.close()
        except ImportError:
            print("Error: Could not import LoginWindow from 'control'.")
            self.close() # Close the dashboard anyway

    def resizeEvent(self, a0):
        """Handle window resize to ensure proper layout scaling"""
        super().resizeEvent(a0)
        # Force layout update
        if hasattr(self, 'tabs'):
            self.tabs.updateGeometry()
        if hasattr(self, 'telemetry_panel'):
            self.telemetry_panel.updateGeometry()
