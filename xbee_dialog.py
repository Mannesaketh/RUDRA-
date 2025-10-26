"""
XBee Dialog Module
Contains InputSourceDialog and XBeeConnectionDialog
"""

import sys
import glob
from PyQt6.QtWidgets import (
    QDialog, QVBoxLayout, QLabel, QRadioButton, QPushButton, QHBoxLayout,
    QMessageBox, QFileDialog, QListWidget, QGroupBox, QComboBox, QWidget, QFrame
)
from PyQt6.QtCore import pyqtSignal, Qt
from PyQt6.QtGui import QFont
from PyQt6.QtCore import QSize

# Import the port listing utility.
# Make sure your XBeeComm class is in a file named xbee_comm.py
try:
    from xbee_comm import XBeeComm
except ImportError:
    print("Warning: xbee_comm.py not found. Port detection will be limited.")
    # Fallback class if xbee_comm isn't available
    class XBeeComm:
        @staticmethod
        def get_available_ports():
            if sys.platform.startswith('win'):
                ports = [f'COM{i + 1}' for i in range(256)]
            elif sys.platform.startswith('linux'):
                ports = glob.glob('/dev/tty[A-Za-z]*')
            elif sys.platform.startswith('darwin'):
                ports = glob.glob('/dev/tty.*')
            else:
                ports = []
            
            # Simple fallback, pyserial is much better
            if not ports:
                 print("No ports found. Install pyserial for better detection.")
            return ports


class InputSourceDialog(QDialog):
    """Dialog for selecting telemetry input source"""
    
    input_source_selected = pyqtSignal(str, object)  # signal with source id and extra data

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Select Input Source")
        self.setMinimumWidth(500)
        self.setModal(True)
        self.init_ui()
        self.init_styles()

    def init_ui(self):
        # Main layout
        self.main_layout = QVBoxLayout(self)
        self.main_layout.setContentsMargins(0, 0, 0, 0) # Full window
        self.main_layout.setSpacing(0)

        # 1. Title Bar
        title_bar = QFrame()
        title_bar.setObjectName("TitleBar")
        title_bar.setMinimumHeight(60)
        title_layout = QHBoxLayout(title_bar)
        title_layout.setContentsMargins(20, 10, 20, 10)
        
        title = QLabel("Choose Telemetry Input Source")
        title.setObjectName("TitleLabel")
        title_layout.addWidget(title)
        self.main_layout.addWidget(title_bar)

        # 2. Content Area
        content_area = QFrame()
        content_area.setObjectName("ContentArea")
        layout = QVBoxLayout(content_area)
        layout.setContentsMargins(25, 20, 25, 20)
        layout.setSpacing(15)
        
        description = QLabel(
            "Select an input method for incoming telemetry data.\n"
            "Choose CSV for simulation or XBee for real-time data."
        )
        description.setObjectName("DescriptionLabel")
        description.setWordWrap(True)
        layout.addWidget(description)

        # Source selection group
        source_group = QFrame()
        source_group.setObjectName("SourceGroupFrame")
        source_layout = QVBoxLayout(source_group)
        source_layout.setContentsMargins(20, 20, 20, 20)
        source_layout.setSpacing(15)

        options_label = QLabel("INPUT SOURCE OPTIONS")
        options_label.setObjectName("OptionsLabel")
        source_layout.addWidget(options_label)
        
        # Radio buttons
        self.radio_csv = QRadioButton("  CSV File (Load from Disk)")
        self.radio_csv.setIconSize(self.radio_csv.fontMetrics().height() * QSize(1,1))
        
        self.radio_xbee_wired = QRadioButton("  XBee (Direct Wired Connection)")
        
        self.radio_xbee_serial = QRadioButton("  XBee (Serial/COM Port - Auto-detect)")
        
        # Set icons using emojis
        self.radio_csv.setText(f"📄 {self.radio_csv.text().strip()}")
        self.radio_xbee_wired.setText(f"🔌 {self.radio_xbee_wired.text().strip()}")
        self.radio_xbee_serial.setText(f"📡 {self.radio_xbee_serial.text().strip()}")

        source_layout.addWidget(self.radio_csv)
        source_layout.addWidget(self.radio_xbee_wired)
        source_layout.addWidget(self.radio_xbee_serial)
        
        layout.addWidget(source_group)
        
        # --- Hidden Configuration Groups (same as your code) ---
        
        # XBee Channel Configuration
        self.channel_group = QGroupBox("📻 XBee Channel Configuration")
        channel_layout = QVBoxLayout()
        
        ch_select_layout = QHBoxLayout()
        ch_select_layout.addWidget(QLabel("Channel (CH):"))
        self.channel_combo = QComboBox()
        for ch in range(0x0B, 0x1B):
            self.channel_combo.addItem(f"0x{ch:02X} (Ch {ch})", ch)
        self.channel_combo.setCurrentIndex(0)
        ch_select_layout.addWidget(self.channel_combo)
        ch_select_layout.addStretch()
        channel_layout.addLayout(ch_select_layout)
        
        pan_layout = QHBoxLayout()
        pan_layout.addWidget(QLabel("PAN ID:"))
        self.pan_id_input = QComboBox()
        self.pan_id_input.setEditable(True)
        self.pan_id_input.addItems(["0x1234", "0xABCD", "0x5678", "0xFFFF"])
        self.pan_id_input.setCurrentText("0x1234")
        pan_layout.addWidget(self.pan_id_input)
        pan_layout.addStretch()
        channel_layout.addLayout(pan_layout)
        
        baud_layout = QHBoxLayout()
        baud_layout.addWidget(QLabel("Baudrate:"))
        self.baudrate_combo = QComboBox()
        self.baudrate_combo.addItems(['9600', '19200', '38400', '57600', '115200'])
        self.baudrate_combo.setCurrentText('9600')
        baud_layout.addWidget(self.baudrate_combo)
        baud_layout.addStretch()
        channel_layout.addLayout(baud_layout)
        
        self.channel_group.setLayout(channel_layout)
        self.channel_group.setVisible(False)
        layout.addWidget(self.channel_group)
        
        # COM ports list
        self.ports_group = QGroupBox("Available COM Ports")
        ports_layout = QVBoxLayout()
        
        self.com_ports_list = QListWidget()
        self.com_ports_list.setMaximumHeight(100)
        ports_layout.addWidget(self.com_ports_list)
        
        refresh_ports_btn = QPushButton("🔄 Refresh Ports")
        refresh_ports_btn.clicked.connect(self.update_com_ports)
        ports_layout.addWidget(refresh_ports_btn)
        
        self.ports_group.setLayout(ports_layout)
        self.ports_group.setVisible(False)
        layout.addWidget(self.ports_group)
        
        layout.addStretch()
        self.main_layout.addWidget(content_area, 1) # Content expands

        # 3. Button Bar
        button_bar = QFrame()
        button_bar.setObjectName("ButtonBar")
        btn_layout = QHBoxLayout(button_bar)
        btn_layout.setContentsMargins(25, 15, 25, 15)
        btn_layout.addStretch()
        
        self.btn_ok = QPushButton("✔ OK")
        self.btn_ok.setObjectName("OkButton")
        
        self.btn_cancel = QPushButton("✖ CANCEL")
        self.btn_cancel.setObjectName("CancelButton")
        
        btn_layout.addWidget(self.btn_ok)
        btn_layout.addWidget(self.btn_cancel)
        self.main_layout.addWidget(button_bar)
        
        # --- Connect signals (same as your code) ---
        self.radio_xbee_serial.toggled.connect(self.on_serial_toggled)
        self.radio_xbee_wired.toggled.connect(self.on_xbee_toggled)
        self.radio_csv.toggled.connect(self.on_csv_toggled)
        
        self.btn_ok.clicked.connect(self.accept_dialog)
        self.btn_cancel.clicked.connect(self.reject)
        
        self.radio_csv.setChecked(True) # Default selection
        self.setMinimumHeight(450) # Initial height


    def init_styles(self):
        self.setStyleSheet("""
            QDialog {
                background-color: #f0f2f5; /* Light gray background */
            }
            
            /* 1. Title Bar */
            #TitleBar {
                background-color: #ffffff;
                border-bottom: 1px solid #e0e0e0;
            }
            #TitleLabel {
                font-size: 18px;
                font-weight: bold;
                color: #333;
            }
            
            /* 2. Content Area */
            #ContentArea {
                background-color: #f0f2f5;
                border: none;
            }
            #DescriptionLabel {
                font-size: 14px;
                color: #555;
            }
            
            /* 3. Source Options Box */
            #SourceGroupFrame {
                background-color: #ffffff;
                border: 1px solid #d9d9d9;
                border-radius: 8px;
            }
            #OptionsLabel {
                font-size: 11px;
                font-weight: bold;
                color: #777;
                padding-bottom: 5px;
                border-bottom: 1px solid #eee;
            }
            
            /* 4. Radio Buttons */
            QRadioButton {
                font-size: 15px;
                color: #333;
                padding: 10px 5px;
                spacing: 12px;
            }
            /* Style the circular indicator */
            QRadioButton::indicator {
                width: 18px;
                height: 18px;
                border-radius: 11px;
                border: 2px solid #bdc3c7; /* Gray border */
                background-color: white;
            }
            /* Style when checked */
            QRadioButton::indicator:checked {
                border: 2px solid #3498db; /* Blue border */
                /* Use a radial gradient to create the inner blue dot */
                background-color: qradialgradient(
                    cx:0.5, cy:0.5, radius: 0.6,
                    fx:0.5, fy:0.5,
                    stop:0.0 #3498db,  /* Inner dot */
                    stop:0.4 #3498db,  /* Inner dot */
                    stop:0.5 white      /* Outer ring */
                );
            }
            
            /* 5. Hidden Groups Styling */
            QGroupBox {
                font-weight: bold;
                border: 1px solid #bdc3c7;
                border-radius: 5px;
                margin-top: 10px;
                padding-top: 15px;
                background-color: #fafafa;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 10px;
                padding: 0 5px;
                background-color: #fafafa;
            }
            QGroupBox[visible="false"] {
                 /* Ensure it takes no space when hidden */
                 max-height: 0px;
                 border: none;
                 margin-top: 0px;
                 padding-top: 0px;
            }
            
            QComboBox, QListWidget, QSpinBox {
                padding: 5px;
                border: 1px solid #bdc3c7;
                border-radius: 4px;
                background-color: white;
                font-size: 13px;
            }
            QListWidget::item:selected {
                background-color: #3498db;
                color: white;
            }
            
            /* 6. Button Bar */
            #ButtonBar {
                background-color: #ffffff;
                border-top: 1px solid #e0e0e0;
            }
            QPushButton {
                font-size: 13px;
                font-weight: bold;
                padding: 10px 24px;
                border-radius: 6px;
                min-width: 80px;
            }
            QPushButton#OkButton {
                background-color: #27ae60; /* Green */
                color: white;
                border: none;
            }
            QPushButton#OkButton:hover {
                background-color: #2ecc71;
            }
            QPushButton#CancelButton {
                background-color: #e74c3c; /* Red */
                color: white;
                border: none;
            }
            QPushButton#CancelButton:hover {
                background-color: #f16c5d;
            }
            QPushButton[text="🔄 Refresh Ports"] {
                background-color: #3498db;
                color: white;
                border: none;
                padding: 8px;
            }
            QPushButton[text="🔄 Refresh Ports"]:hover {
                background-color: #5dade2;
            }
            
        """)

    # --- LOGIC METHODS (Unchanged from your code) ---

    def on_csv_toggled(self, checked):
        """Hide XBee-specific groups if CSV is selected."""
        if checked:
            self.channel_group.setVisible(False)
            self.ports_group.setVisible(False)
            self.setMinimumHeight(450) # Resize
            self.adjustSize()

    def on_xbee_toggled(self, checked):
        """Show/hide channel configuration when XBee options are toggled"""
        # This handles the "Wired" option
        if checked:
            self.channel_group.setVisible(True)
            self.ports_group.setVisible(False) # Wired doesn't need COM port list
            self.setMinimumHeight(600) # Resize
            self.adjustSize()
        elif not self.radio_xbee_serial.isChecked():
            self.channel_group.setVisible(False)

    def on_serial_toggled(self, checked):
        """Show/hide COM ports list and channel config when serial option is toggled"""
        if checked:
            self.ports_group.setVisible(True)
            self.channel_group.setVisible(True)
            self.update_com_ports()
            self.setMinimumHeight(700) # Resize
            self.adjustSize()
        else:
            self.ports_group.setVisible(False)
            if not self.radio_xbee_wired.isChecked():
                self.channel_group.setVisible(False)

    def update_com_ports(self):
        """Update the list of available COM ports"""
        self.com_ports_list.clear()
        ports = XBeeComm.get_available_ports()
        
        if ports:
            self.com_ports_list.addItems(ports)
            self.com_ports_list.setCurrentRow(0)
        else:
            self.com_ports_list.addItem("❌ No COM ports detected")
            self.com_ports_list.item(0).setFlags(Qt.ItemFlag.NoItemFlags)

    def accept_dialog(self):
        """Handle OK button click (Unchanged from your logic)"""
        if self.radio_csv.isChecked():
            path, _ = QFileDialog.getOpenFileName(
                self, "Select CSV File", "", "CSV Files (*.csv);;All Files (*)"
            )
            if not path:
                # User cancelled file dialog, just return without closing
                return
            self.input_source_selected.emit("csv", path)
            self.accept()
            
        elif self.radio_xbee_wired.isChecked():
            channel_config = {
                'channel': self.channel_combo.currentData(),
                'pan_id': self.pan_id_input.currentText(),
                'baudrate': int(self.baudrate_combo.currentText())
            }
            self.input_source_selected.emit("xbee_wired", channel_config)
            self.accept()
            
        elif self.radio_xbee_serial.isChecked():
            selected_port = None
            if self.com_ports_list.currentItem():
                selected_port = self.com_ports_list.currentItem().text()
                if "No COM ports" in selected_port or selected_port.startswith("❌"):
                    QMessageBox.warning(
                        self, "No Port Available", 
                        "No serial port detected. Please:\n"
                        "1. Connect your XBee device\n"
                        "2. Click 'Refresh Ports'\n"
                        "3. Select a port from the list"
                    )
                    return
            else:
                QMessageBox.warning(self, "No Port Selected", "Please select a COM port from the list.")
                return
            
            xbee_config = {
                'port': selected_port,
                'channel': self.channel_combo.currentData(),
                'pan_id': self.pan_id_input.currentText(),
                'baudrate': int(self.baudrate_combo.currentText())
            }
            self.input_source_selected.emit("xbee_serial", xbee_config)
            self.accept()
            
        else:
            QMessageBox.warning(self, "No Selection", "Please select an input source.")


class XBeeConnectionDialog(QDialog):
    """XBee Connection Manager Dialog - Second stage connection dialog"""
    
    connection_established = pyqtSignal(object)  # Emits connection details
    
    def __init__(self, parent=None, channel_config=None):
        super().__init__(parent)
        self.setWindowTitle("XBee Connection Manager")
        self.setMinimumWidth(550)
        self.setModal(True)
        self.channel_config = channel_config or {}
        self.init_ui()
        self.init_styles()
    
    def init_ui(self):
        """Initialize the UI components"""
        layout = QVBoxLayout(self)
        layout.setSpacing(15)
        layout.setContentsMargins(20, 20, 20, 20)
        
        # Title
        title = QLabel("📡 XBee Connection Manager")
        title.setFont(QFont("Arial", 16, QFont.Weight.Bold))
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(title)
        
        # Display Channel Configuration if provided
        if self.channel_config:
            config_group = QGroupBox("📻 Channel Configuration")
            config_group.setStyleSheet("""
                QGroupBox {
                    font-weight: bold;
                    border: 2px solid #ff8c00;
                    border-radius: 8px;
                    margin-top: 12px;
                    padding: 15px;
                    background-color: #fff8e7;
                }
                QGroupBox::title {
                    subcontrol-origin: margin;
                    left: 15px;
                    padding: 0 8px;
                    color: #ff8c00;
                }
            """)
            
            config_layout = QVBoxLayout()
            
            channel = self.channel_config.get('channel', 0x0B)
            pan_id = self.channel_config.get('pan_id', '0x1234')
            baudrate = self.channel_config.get('baudrate', 9600)
            
            config_info = QLabel(
                f"<b>Channel:</b> 0x{channel:02X} (Ch {channel})<br>"
                f"<b>PAN ID:</b> {pan_id}<br>"
                f"<b>Baudrate:</b> {baudrate} bps"
            )
            config_info.setStyleSheet("font-size: 13px; padding: 5px;")
            config_layout.addWidget(config_info)
            
            config_group.setLayout(config_layout)
            layout.addWidget(config_group)
        
        # COM Port Selection
        port_group = QGroupBox("🔌 COM Port Selection")
        port_layout = QVBoxLayout()
        
        port_select_layout = QHBoxLayout()
        port_select_layout.addWidget(QLabel("Select Port:"))
        
        self.port_combo = QComboBox()
        self.port_combo.setMinimumWidth(150)
        self._refresh_ports()
        port_select_layout.addWidget(self.port_combo)
        
        refresh_btn = QPushButton("🔄 Refresh")
        refresh_btn.clicked.connect(self._refresh_ports)
        port_select_layout.addWidget(refresh_btn)
        
        port_layout.addLayout(port_select_layout)
        port_group.setLayout(port_layout)
        layout.addWidget(port_group)
        
        # Baudrate Selection
        baud_group = QGroupBox("⚡ Baudrate")
        baud_layout = QHBoxLayout()
        
        baud_layout.addWidget(QLabel("Baudrate:"))
        self.baudrate_combo = QComboBox()
        self.baudrate_combo.addItems(['9600', '19200', '38400', '57600', '115200'])
        
        # Set baudrate from channel_config if provided
        if self.channel_config.get('baudrate'):
            baudrate_str = str(self.channel_config['baudrate'])
            index = self.baudrate_combo.findText(baudrate_str)
            if index >= 0:
                self.baudrate_combo.setCurrentIndex(index)
            else:
                self.baudrate_combo.setCurrentText('9600')
        else:
            self.baudrate_combo.setCurrentText('9600')
        
        baud_layout.addWidget(self.baudrate_combo)
        baud_layout.addStretch()
        
        baud_group.setLayout(baud_layout)
        layout.addWidget(baud_group)
        
        # Status indicator
        self.status_label = QLabel("⚫ Not Connected")
        self.status_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.status_label.setStyleSheet("""
            font-size: 14px;
            font-weight: bold;
            padding: 10px;
            background-color: #f0f0f0;
            border-radius: 5px;
        """)
        layout.addWidget(self.status_label)
        
        # Buttons
        button_layout = QHBoxLayout()
        button_layout.addStretch()
        
        self.connect_btn = QPushButton("✔ Connect")
        self.connect_btn.setMinimumWidth(120)
        self.connect_btn.clicked.connect(self._on_connect)
        
        cancel_btn = QPushButton("✖ Cancel")
        cancel_btn.setMinimumWidth(120)
        cancel_btn.clicked.connect(self.reject)
        
        button_layout.addWidget(self.connect_btn)
        button_layout.addWidget(cancel_btn)
        
        layout.addLayout(button_layout)
    
    def init_styles(self):
        """Apply stylesheet"""
        self.setStyleSheet("""
            QDialog {
                background-color: #f5f5f5;
            }
            QGroupBox {
                font-weight: bold;
                border: 1px solid #bdc3c7;
                border-radius: 6px;
                margin-top: 12px;
                padding: 15px;
                background-color: white;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 12px;
                padding: 0 6px;
            }
            QComboBox {
                padding: 6px;
                border: 1px solid #bdc3c7;
                border-radius: 4px;
                background-color: white;
                min-height: 25px;
            }
            QPushButton {
                padding: 10px 20px;
                border-radius: 5px;
                font-weight: bold;
                font-size: 13px;
            }
            QPushButton[text*="Connect"] {
                background-color: #27ae60;
                color: white;
                border: none;
            }
            QPushButton[text*="Connect"]:hover {
                background-color: #2ecc71;
            }
            QPushButton[text*="Cancel"] {
                background-color: #e74c3c;
                color: white;
                border: none;
            }
            QPushButton[text*="Cancel"]:hover {
                background-color: #f16c5d;
            }
            QPushButton[text*="Refresh"] {
                background-color: #3498db;
                color: white;
                border: none;
                padding: 6px 12px;
            }
            QPushButton[text*="Refresh"]:hover {
                background-color: #5dade2;
            }
        """)
    
    def _refresh_ports(self):
        """Refresh available COM ports"""
        self.port_combo.clear()
        
        try:
            ports = XBeeComm.get_available_ports()
            if ports:
                # Add detected ports first
                self.port_combo.addItems(ports)
                self.port_combo.insertSeparator(self.port_combo.count())
                # Add common manual options
                self.port_combo.addItem("─── Manual Selection ───")
                for i in range(8, 12):  # COM8 to COM11
                    port_name = f"COM{i}"
                    if port_name not in ports:
                        self.port_combo.addItem(port_name)
            else:
                # No ports detected - provide manual options
                self.port_combo.addItem("COM8")
                self.port_combo.addItem("COM9")
                self.port_combo.addItem("COM10")
                self.port_combo.addItem("COM11")
                self.port_combo.insertSeparator(self.port_combo.count())
                self.port_combo.addItem("─── Other Ports ───")
                self.port_combo.addItem("COM1")
                self.port_combo.addItem("COM2")
                self.port_combo.addItem("COM3")
                self.port_combo.addItem("COM4")
                self.port_combo.addItem("COM5")
                self.port_combo.addItem("COM6")
                self.port_combo.addItem("COM7")
        except Exception as e:
            # On error, provide manual COM port options
            self.port_combo.addItem("COM8")
            self.port_combo.addItem("COM9")
            self.port_combo.addItem("COM10")
            self.port_combo.addItem("COM11")
            self.port_combo.insertSeparator(self.port_combo.count())
            self.port_combo.addItem("COM1")
            self.port_combo.addItem("COM2")
            self.port_combo.addItem("COM3")
            self.port_combo.addItem("COM4")
            print(f"Port detection error: {e}")
    
    def _on_connect(self):
        """Handle connect button click"""
        selected_port = self.port_combo.currentText()
        
        # Filter out separator and label items
        if not selected_port or selected_port.startswith("───") or "Manual Selection" in selected_port or "Other Ports" in selected_port:
            QMessageBox.warning(
                self, 
                "No Port Selected",
                "Please select a valid COM port (e.g., COM8, COM9, COM10, COM11)."
            )
            return
        
        try:
            baudrate = int(self.baudrate_combo.currentText())
        except ValueError:
            baudrate = 9600
        
        # Prepare connection data
        connection_data = {
            'port': selected_port,
            'baudrate': baudrate,
            'channel_config': self.channel_config
        }
        
        # Update status
        self.status_label.setText(f"🟢 Connecting to {selected_port}...")
        self.status_label.setStyleSheet("""
            font-size: 14px;
            font-weight: bold;
            padding: 10px;
            background-color: #d4edda;
            color: #155724;
            border-radius: 5px;
        """)
        
        # Emit signal
        self.connection_established.emit(connection_data)
        
        # Close dialog
        self.accept()


# --- Example of how to run this window (for testing) ---
if __name__ == '__main__':
    import sys
    from PyQt6.QtWidgets import QApplication

    app = QApplication(sys.argv)
    
    # This is how your DashboardWindow would use it
    dialog = InputSourceDialog()
    
    # Connect the signal
    def on_source_selected(source_type, data):
        print(f"Signal emitted!")
        print(f"Source Type: {source_type}")
        print(f"Data: {data}")
        
    dialog.input_source_selected.connect(on_source_selected)
    
    # Show the dialog
    dialog.exec()