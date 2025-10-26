"""
Input Source Selection Dialog
Allows users to choose between CSV file, XBee Wired, or XBee Serial connection
"""

from PyQt6.QtWidgets import (
    QDialog, QVBoxLayout, QLabel, QRadioButton, QPushButton, QHBoxLayout,
    QMessageBox, QFileDialog, QListWidget, QGroupBox, QComboBox, QSpinBox
)
from PyQt6.QtCore import pyqtSignal, Qt

import sys
import glob


class InputSourceDialog(QDialog):
    """Dialog for selecting telemetry input source"""
    
    input_source_selected = pyqtSignal(str, object)  # signal with source id and extra data

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("📡 Select Input Source")
        self.setMinimumWidth(500)
        self.setMinimumHeight(400)
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout(self)
        
        # Title and description
        title = QLabel("<b>Choose Telemetry Input Source</b>")
        title.setStyleSheet("""
            QLabel {
                font-size: 16px;
                color: #2c3e50;
                padding: 10px;
                background-color: #ecf0f1;
                border-radius: 5px;
            }
        """)
        layout.addWidget(title)
        
        description = QLabel(
            "Select an input method for incoming telemetry data.\n"
            "Choose CSV for simulation or XBee for real-time data."
        )
        description.setStyleSheet("padding: 5px; color: #7f8c8d;")
        layout.addWidget(description)
        
        # Source selection group
        source_group = QGroupBox("Input Source Options")
        source_group.setStyleSheet("""
            QGroupBox {
                font-weight: bold;
                border: 2px solid #bdc3c7;
                border-radius: 5px;
                margin: 10px 0px;
                padding-top: 15px;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 10px;
                padding: 0 5px;
            }
        """)
        source_layout = QVBoxLayout()
        
        # Radio buttons
        self.radio_csv = QRadioButton("📄 CSV File (Load from Disk)")
        self.radio_csv.setStyleSheet("font-size: 13px; padding: 5px;")
        
        self.radio_xbee_wired = QRadioButton("🔌 XBee (Direct Wired Connection)")
        self.radio_xbee_wired.setStyleSheet("font-size: 13px; padding: 5px;")
        
        self.radio_xbee_serial = QRadioButton("📡 XBee (Serial/COM Port - Auto-detect)")
        self.radio_xbee_serial.setStyleSheet("font-size: 13px; padding: 5px;")
        
        source_layout.addWidget(self.radio_csv)
        source_layout.addWidget(self.radio_xbee_wired)
        source_layout.addWidget(self.radio_xbee_serial)
        
        source_group.setLayout(source_layout)
        layout.addWidget(source_group)
        
        # XBee Channel Configuration (initially hidden)
        channel_group = QGroupBox("📻 XBee Channel Configuration")
        channel_group.setStyleSheet("""
            QGroupBox {
                font-weight: bold;
                border: 2px solid #e67e22;
                border-radius: 5px;
                margin: 5px 0px;
                padding-top: 15px;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 10px;
                padding: 0 5px;
            }
        """)
        channel_layout = QVBoxLayout()
        
        # Channel selection
        ch_select_layout = QHBoxLayout()
        ch_select_layout.addWidget(QLabel("Channel (CH):"))
        self.channel_combo = QComboBox()
        # XBee supports channels 0x0B to 0x1A (11-26 in decimal, 2.4 GHz ISM band)
        for ch in range(0x0B, 0x1B):
            self.channel_combo.addItem(f"0x{ch:02X} (Ch {ch})", ch)
        self.channel_combo.setCurrentIndex(0)  # Default to 0x0B
        self.channel_combo.setStyleSheet("""
            QComboBox {
                padding: 5px;
                border: 1px solid #bdc3c7;
                border-radius: 3px;
                background: white;
            }
        """)
        ch_select_layout.addWidget(self.channel_combo)
        ch_select_layout.addStretch()
        channel_layout.addLayout(ch_select_layout)
        
        # PAN ID selection
        pan_layout = QHBoxLayout()
        pan_layout.addWidget(QLabel("PAN ID:"))
        self.pan_id_input = QComboBox()
        self.pan_id_input.setEditable(True)
        self.pan_id_input.addItems(["0x1234", "0xABCD", "0x5678", "0xFFFF"])
        self.pan_id_input.setCurrentText("0x1234")
        self.pan_id_input.setStyleSheet("""
            QComboBox {
                padding: 5px;
                border: 1px solid #bdc3c7;
                border-radius: 3px;
                background: white;
            }
        """)
        pan_layout.addWidget(self.pan_id_input)
        pan_layout.addStretch()
        channel_layout.addLayout(pan_layout)
        
        # Baudrate selection
        baud_layout = QHBoxLayout()
        baud_layout.addWidget(QLabel("Baudrate:"))
        self.baudrate_combo = QComboBox()
        self.baudrate_combo.addItems(['9600', '19200', '38400', '57600', '115200'])
        self.baudrate_combo.setCurrentText('9600')
        self.baudrate_combo.setStyleSheet("""
            QComboBox {
                padding: 5px;
                border: 1px solid #bdc3c7;
                border-radius: 3px;
                background: white;
            }
        """)
        baud_layout.addWidget(self.baudrate_combo)
        baud_layout.addStretch()
        channel_layout.addLayout(baud_layout)
        
        # Info label
        info_label = QLabel(
            "ℹ️ Ensure CanSat XBee is configured with the same Channel and PAN ID"
        )
        info_label.setStyleSheet("""
            QLabel {
                color: #e67e22;
                font-size: 11px;
                padding: 5px;
                background-color: #fef5e7;
                border-radius: 3px;
            }
        """)
        info_label.setWordWrap(True)
        channel_layout.addWidget(info_label)
        
        channel_group.setLayout(channel_layout)
        channel_group.setVisible(False)
        self.channel_group = channel_group
        layout.addWidget(channel_group)
        
        # COM ports list (initially hidden)
        ports_group = QGroupBox("Available COM Ports")
        ports_group.setStyleSheet("""
            QGroupBox {
                font-weight: bold;
                border: 2px solid #3498db;
                border-radius: 5px;
                margin: 5px 0px;
                padding-top: 15px;
            }
        """)
        ports_layout = QVBoxLayout()
        
        self.com_ports_list = QListWidget()
        self.com_ports_list.setStyleSheet("""
            QListWidget {
                background-color: #f8f9fa;
                border: 1px solid #ddd;
                border-radius: 3px;
                padding: 5px;
                font-size: 12px;
            }
            QListWidget::item:selected {
                background-color: #3498db;
                color: white;
            }
        """)
        ports_layout.addWidget(self.com_ports_list)
        
        refresh_ports_btn = QPushButton("🔄 Refresh Ports")
        refresh_ports_btn.clicked.connect(self.update_com_ports)
        refresh_ports_btn.setStyleSheet("""
            QPushButton {
                background-color: #3498db;
                color: white;
                border: none;
                border-radius: 4px;
                padding: 8px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #2980b9;
            }
        """)
        ports_layout.addWidget(refresh_ports_btn)
        
        ports_group.setLayout(ports_layout)
        ports_group.setVisible(False)
        self.ports_group = ports_group
        layout.addWidget(ports_group)
        
        # Buttons
        btn_layout = QHBoxLayout()
        
        btn_ok = QPushButton("✔ OK")
        btn_ok.setStyleSheet("""
            QPushButton {
                background-color: #27ae60;
                color: white;
                border: none;
                border-radius: 5px;
                padding: 10px 25px;
                font-weight: bold;
                font-size: 13px;
            }
            QPushButton:hover {
                background-color: #229954;
            }
        """)
        
        btn_cancel = QPushButton("✖ Cancel")
        btn_cancel.setStyleSheet("""
            QPushButton {
                background-color: #e74c3c;
                color: white;
                border: none;
                border-radius: 5px;
                padding: 10px 25px;
                font-weight: bold;
                font-size: 13px;
            }
            QPushButton:hover {
                background-color: #c0392b;
            }
        """)
        
        btn_layout.addStretch()
        btn_layout.addWidget(btn_ok)
        btn_layout.addWidget(btn_cancel)
        layout.addLayout(btn_layout)
        
        # Connect signals
        self.radio_xbee_serial.toggled.connect(self.on_serial_toggled)
        self.radio_xbee_wired.toggled.connect(self.on_xbee_toggled)
        btn_ok.clicked.connect(self.accept_dialog)
        btn_cancel.clicked.connect(self.reject)
        
        self.setLayout(layout)

    def on_xbee_toggled(self, checked):
        """Show/hide channel configuration when XBee options are toggled"""
        if checked:
            self.channel_group.setVisible(True)
        elif not self.radio_xbee_serial.isChecked():
            self.channel_group.setVisible(False)

    def on_serial_toggled(self, checked):
        """Show/hide COM ports list and channel config when serial option is toggled"""
        if checked:
            self.ports_group.setVisible(True)
            self.channel_group.setVisible(True)
            self.update_com_ports()
        else:
            self.ports_group.setVisible(False)
            if not self.radio_xbee_wired.isChecked():
                self.channel_group.setVisible(False)

    def update_com_ports(self):
        """Update the list of available COM ports"""
        self.com_ports_list.clear()
        ports = self.list_serial_ports()
        
        if ports:
            self.com_ports_list.addItems(ports)
            # Select first port by default
            self.com_ports_list.setCurrentRow(0)
        else:
            self.com_ports_list.addItem("❌ No COM ports detected")
            self.com_ports_list.item(0).setFlags(Qt.ItemFlag.NoItemFlags)

    def list_serial_ports(self):
        """Cross-platform serial port discovery"""
        result = []
        
        try:
            import serial.tools.list_ports
            # Use pyserial's built-in port detection
            ports = serial.tools.list_ports.comports()
            result = [port.device for port in ports]
        except ImportError:
            # Fallback method if pyserial is not available
            if sys.platform.startswith('win'):
                # Windows COM ports
                import serial
                for i in range(256):
                    try:
                        port = f'COM{i}'
                        s = serial.Serial(port)
                        s.close()
                        result.append(port)
                    except:
                        pass
            elif sys.platform.startswith('linux') or sys.platform.startswith('cygwin'):
                result = glob.glob('/dev/tty[A-Za-z]*')
            elif sys.platform.startswith('darwin'):
                result = glob.glob('/dev/tty.*')
        
        return sorted(result)

    def accept_dialog(self):
        """Handle OK button click"""
        if self.radio_csv.isChecked():
            # CSV file selection
            path, _ = QFileDialog.getOpenFileName(
                self, "Select CSV File", "", "CSV Files (*.csv);;All Files (*)"
            )
            if not path:
                QMessageBox.warning(self, "No File Selected", "Please select a CSV file or cancel.")
                return
            self.input_source_selected.emit("csv", path)
            self.accept()
            
        elif self.radio_xbee_wired.isChecked():
            # XBee wired connection with channel config
            channel_config = {
                'channel': self.channel_combo.currentData(),
                'pan_id': self.pan_id_input.currentText(),
                'baudrate': int(self.baudrate_combo.currentText())
            }
            self.input_source_selected.emit("xbee_wired", channel_config)
            QMessageBox.information(
                self, "XBee Wired Configuration", 
                f"Ensure your XBee wired interface is configured with:\n\n"
                f"📻 Channel: {self.channel_combo.currentText()}\n"
                f"🔢 PAN ID: {self.pan_id_input.currentText()}\n"
                f"⚡ Baudrate: {self.baudrate_combo.currentText()}\n\n"
                "The system will now open the connection dialog."
            )
            self.accept()
            
        elif self.radio_xbee_serial.isChecked():
            # XBee serial/COM port with channel config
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
            
            # Include channel configuration with port info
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
