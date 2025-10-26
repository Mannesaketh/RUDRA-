"""
XBee Communication Module for RUDRA Ground Station
Handles serial communication with XBee module for telemetry data
"""

import serial
import threading
import time
import json
from PyQt6.QtCore import QObject, pyqtSignal, QTimer
from PyQt6.QtWidgets import QMessageBox
import serial.tools.list_ports


class XBeeComm(QObject):
    """XBee communication handler"""
    
    # Signals for communication events
    connection_changed = pyqtSignal(bool)  # True = connected, False = disconnected
    data_received = pyqtSignal(dict)  # Telemetry data dictionary
    error_occurred = pyqtSignal(str)  # Error messages
    
    def __init__(self):
        super().__init__()
        self.serial_connection = None
        self.is_connected = False
        self.is_running = False
        self.read_thread = None
        self.port = None
        self.baudrate = 9600  # Standard XBee baudrate
        
        # Data packet structure for CanSat telemetry
        self.expected_fields = [
            'mission_time', 'altitude', 'temperature', 'pressure', 
            'humidity', 'gps_lat', 'gps_lon', 'gps_altitude', 'velocity',
            'signal_strength', 'battery', 'cpu_usage', 'comm_redundant'
        ]
    
    @staticmethod
    def get_available_ports():
        """Get list of available COM ports"""
        ports = serial.tools.list_ports.comports()
        return [port.device for port in ports]
    
    def connect(self, port, baudrate=9600):
        """Connect to XBee module on specified COM port"""
        try:
            self.port = port
            self.baudrate = baudrate
            
            # Attempt to open serial connection
            self.serial_connection = serial.Serial(
                port=port,
                baudrate=baudrate,
                timeout=1,
                parity=serial.PARITY_NONE,
                stopbits=serial.STOPBITS_ONE,
                bytesize=serial.EIGHTBITS
            )
            
            if self.serial_connection.is_open:
                self.is_connected = True
                self.is_running = True
                
                # Start reading thread
                self.read_thread = threading.Thread(target=self._read_data_loop, daemon=True)
                self.read_thread.start()
                
                self.connection_changed.emit(True)
                return True
            else:
                self.error_occurred.emit(f"Failed to open port {port}")
                return False
                
        except Exception as e:
            self.error_occurred.emit(f"Connection error: {str(e)}")
            return False
    
    def disconnect(self):
        """Disconnect from XBee module"""
        self.is_running = False
        self.is_connected = False
        
        if self.serial_connection and self.serial_connection.is_open:
            self.serial_connection.close()
        
        self.connection_changed.emit(False)
    
    def _read_data_loop(self):
        """Background thread for reading serial data"""
        while self.is_running and self.serial_connection and self.serial_connection.is_open:
            try:
                if self.serial_connection.in_waiting > 0:
                    # Read line from serial
                    raw_data = self.serial_connection.readline().decode('utf-8').strip()
                    
                    if raw_data:
                        # Parse the received data
                        parsed_data = self._parse_telemetry_data(raw_data)
                        if parsed_data:
                            self.data_received.emit(parsed_data)
                
                time.sleep(0.1)  # Small delay to prevent CPU overload
                
            except Exception as e:
                self.error_occurred.emit(f"Read error: {str(e)}")
                break
    
    def _parse_telemetry_data(self, raw_data):
        """Parse raw telemetry data from XBee"""
        try:
            # Expected format: CSV or JSON
            # CSV format: mission_time,altitude,temp,pressure,humidity,lat,lon,signal,battery,cpu
            # JSON format: {"mission_time": 123, "altitude": 456, ...}
            
            if raw_data.startswith('{') and raw_data.endswith('}'):
                # JSON format
                data = json.loads(raw_data)
            else:
                # CSV format
                values = raw_data.split(',')
                if len(values) >= len(self.expected_fields):
                    data = {}
                    for i, field in enumerate(self.expected_fields):
                        try:
                            data[field] = float(values[i])
                        except (ValueError, IndexError):
                            data[field] = 0.0
                else:
                    return None
            
            # Validate required fields
            if 'mission_time' in data and 'altitude' in data:
                return data
            else:
                return None
                
        except Exception as e:
            self.error_occurred.emit(f"Parse error: {str(e)}")
            return None
    
    def send_command(self, command):
        """Send command to XBee module"""
        if self.is_connected and self.serial_connection:
            try:
                self.serial_connection.write(f"{command}\n".encode('utf-8'))
                return True
            except Exception as e:
                self.error_occurred.emit(f"Send error: {str(e)}")
                return False
        return False


class XBeeManager(QObject):
    """Higher-level XBee management with GUI integration"""
    
    # Signals for GUI updates
    telemetry_updated = pyqtSignal(dict)
    connection_status_changed = pyqtSignal(bool, str)  # connected, port_info
    
    def __init__(self):
        super().__init__()
        self.xbee_comm = XBeeComm()
        self.current_port = None
        self.last_data_time = 0
        
        # Connect signals
        self.xbee_comm.connection_changed.connect(self._on_connection_changed)
        self.xbee_comm.data_received.connect(self._on_data_received)
        self.xbee_comm.error_occurred.connect(self._on_error)
        
        # Connection watchdog timer
        self.watchdog_timer = QTimer()
        self.watchdog_timer.timeout.connect(self._check_connection_health)
        self.watchdog_timer.start(5000)  # Check every 5 seconds
    
    def get_available_ports(self):
        """Get available COM ports for XBee connection"""
        return XBeeComm.get_available_ports()
    
    def connect_to_port(self, port, baudrate=9600):
        """Connect to specified COM port"""
        if self.xbee_comm.is_connected:
            self.disconnect()
        
        success = self.xbee_comm.connect(port, baudrate)
        if success:
            self.current_port = port
        return success
    
    def disconnect(self):
        """Disconnect from current port"""
        self.xbee_comm.disconnect()
        self.current_port = None
    
    def send_command(self, command):
        """Send command through XBee"""
        return self.xbee_comm.send_command(command)
    
    def is_connected(self):
        """Check if XBee is connected"""
        return self.xbee_comm.is_connected
    
    def _on_connection_changed(self, connected):
        """Handle connection status changes"""
        port_info = self.current_port if connected and self.current_port else ""
        self.connection_status_changed.emit(connected, port_info)
    
    def _on_data_received(self, data):
        """Handle received telemetry data"""
        self.last_data_time = time.time()
        self.telemetry_updated.emit(data)
    
    def _on_error(self, error_msg):
        """Handle XBee communication errors"""
        print(f"XBee Error: {error_msg}")
        # Could emit a signal for GUI error display
    
    def _check_connection_health(self):
        """Check if we're still receiving data"""
        if self.xbee_comm.is_connected:
            current_time = time.time()
            if current_time - self.last_data_time > 10:  # No data for 10 seconds
                print("⚠️ Warning: No telemetry data received for 10+ seconds")