from PyQt6.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QGridLayout, QLabel
import pyqtgraph as pg
from PyQt6.QtCore import QTimer, Qt
from PyQt6.QtGui import QFont
import pandas as pd

class PlotTab(QWidget):
    def __init__(self):
        super().__init__()
        
        # Data source modes
        self.csv_data = None
        self.csv_index = 0
        self.xbee_data = None
        self.data_mode = "waiting"  # "waiting", "xbee", "csv"
        
        # Main layout
        main_layout = QVBoxLayout()
        
        # Status label
        self.status_label = QLabel("📡 Waiting for XBee Connection...")
        self.status_label.setStyleSheet("""
            QLabel {
                background-color: #f39c12;
                color: white;
                padding: 8px;
                border-radius: 5px;
                font-weight: bold;
                font-size: 12px;
            }
        """)
        main_layout.addWidget(self.status_label)
        
        # Create a grid layout for better organization
        layout = QGridLayout()
        layout.setSpacing(10)  # Add some spacing between plots
        
        # Custom plot styles matching the reference image
        plot_styles = {
            'background': '#f8f8f8',  # Light gray background like the reference
            'title_size': '11pt',
            'title_color': '#000000',
            'axis_color': '#333333',
            'grid_color': '#d0d0d0',
            'grid_alpha': 0.5
        }

        # Function to setup common plot properties with reference image style
        def setup_plot(title, color='#3498db', y_label='', y_unit=''):
            plot = pg.PlotWidget()
            plot.setBackground(plot_styles['background'])
            
            # Set title with proper styling
            plot.setTitle(title, 
                         size=plot_styles['title_size'], 
                         color=plot_styles['title_color'])
            
            # Style the axes with darker lines for better visibility
            axis_pen = pg.mkPen(color=plot_styles['axis_color'], width=1.5)
            plot.getAxis('left').setPen(axis_pen)
            plot.getAxis('bottom').setPen(axis_pen)
            
            # Enable grid with matching style from reference
            plot.showGrid(x=True, y=True, alpha=plot_styles['grid_alpha'])
            
            # Set axis labels with units
            if y_label:
                plot.setLabel('left', y_label, units=y_unit)
            plot.setLabel('bottom', 'Time', units='s')
            
            # Create curve with solid color line (no fill) - matching reference style
            curve = plot.plot(
                pen=pg.mkPen(color=color, width=2, style=Qt.PenStyle.SolidLine),
                symbol='o',  # Add circular markers like in reference
                symbolSize=4,
                symbolBrush=color,
                symbolPen=None
            )
            return plot, curve

        # Altitude Plot (Top Left) - Yellow like reference
        self.alt_plot, self.alt_curve = setup_plot(
            "Altitude (m)", 
            "#FFD700",  # Golden Yellow matching reference
            "Altitude", "m"
        )
        layout.addWidget(self.alt_plot, 0, 0)

        # Temperature Plot (Top Right) - Orange/Red like reference
        self.temp_plot, self.temp_curve = setup_plot(
            "Temperature (°C)", 
            "#FF4500",  # Orange-Red matching reference
            "Temperature", "°C"
        )
        layout.addWidget(self.temp_plot, 0, 1)

        # Pressure Plot (Bottom Left) - Cyan/Blue like reference
        self.pressure_plot, self.pressure_curve = setup_plot(
            "Pressure (hPa)", 
            "#00BFFF",  # Deep Sky Blue matching reference
            "Pressure", "hPa"
        )
        layout.addWidget(self.pressure_plot, 1, 0)

        # Humidity Plot (Bottom Right) - Purple like reference
        self.humidity_plot, self.humidity_curve = setup_plot(
            "Humidity (%)", 
            "#8B7AB8",  # Purple matching reference
            "Humidity", "%"
        )
        layout.addWidget(self.humidity_plot, 1, 1)

        # Add plots layout to main layout
        main_layout.addLayout(layout)
        
        self.setLayout(main_layout)

        # Initialize data arrays - NO DUMMY DATA, just zeros for clean start
        self.data_points = 100
        self.x_data = list(range(self.data_points))
        self.alt_data = [0] * self.data_points
        self.temp_data = [0] * self.data_points  # Changed from 25 to 0 - no dummy values
        self.pressure_data = [0] * self.data_points  # Changed from 1013 to 0 - no dummy values
        self.humidity_data = [0] * self.data_points  # Changed from 40 to 0 - no dummy values


        # Enable auto-ranging on Y-axis for all plots
        self.alt_plot.enableAutoRange(axis='y', enable=True)
        self.temp_plot.enableAutoRange(axis='y', enable=True)
        self.pressure_plot.enableAutoRange(axis='y', enable=True)
        self.humidity_plot.enableAutoRange(axis='y', enable=True)

        self.timer = QTimer()
        self.timer.timeout.connect(self.update_data)
        self.timer.start(1000)  # Update every second

    def update_data(self):
        """Update plots based on current data source"""
        if self.data_mode == "csv" and self.csv_data is not None:
            # CSV playback mode
            self._update_from_csv()
        elif self.data_mode == "xbee" and self.xbee_data is not None:
            # XBee telemetry mode
            self._update_from_xbee()
        else:
            # Waiting mode - keep last values or show zeros
            self._update_waiting()
    
    def _update_waiting(self):
        """Show waiting state - maintain current values"""
        # Don't update data, just maintain current display
        pass
    
    def _update_from_xbee(self):
        """Update plots from XBee telemetry data."""
        if self.xbee_data and isinstance(self.xbee_data, dict):
            # Extract data from XBee telemetry
            new_alt = self.xbee_data.get('altitude', self.alt_data[-1])
            new_temp = self.xbee_data.get('temperature', self.temp_data[-1])
            new_pressure = self.xbee_data.get('pressure', self.pressure_data[-1])
            new_humidity = self.xbee_data.get('humidity', self.humidity_data[-1])
            
            # Update data arrays
            self.alt_data = self.alt_data[1:] + [new_alt]
            self.temp_data = self.temp_data[1:] + [new_temp]
            self.pressure_data = self.pressure_data[1:] + [new_pressure]
            self.humidity_data = self.humidity_data[1:] + [new_humidity]
            
            # Update plots with numeric validation
            try:
                # Convert to lists of floats to ensure compatibility with pyqtgraph
                alt_data_clean = [float(x) for x in self.alt_data]
                temp_data_clean = [float(x) for x in self.temp_data]
                pressure_data_clean = [float(x) for x in self.pressure_data]
                humidity_data_clean = [float(x) for x in self.humidity_data]
                
                # Update plots with clean numeric data
                self.alt_curve.setData(self.x_data, alt_data_clean)
                self.temp_curve.setData(self.x_data, temp_data_clean)
                self.pressure_curve.setData(self.x_data, pressure_data_clean)
                self.humidity_curve.setData(self.x_data, humidity_data_clean)
                
            except (ValueError, TypeError) as e:
                print(f"⚠️ Data conversion error in XBee update: {e}")
                # Keep previous data if conversion fails
    
    def _update_from_csv(self):
        """Update plots from loaded CSV data."""
        if self.csv_data is None or len(self.csv_data) == 0:
            return  # No CSV data available
            
        if self.csv_index >= len(self.csv_data):
            # Loop back to start
            self.csv_index = 0
        
        row = self.csv_data.iloc[self.csv_index]
        
        # Extract data from CSV with comprehensive column name mapping and type conversion
        def safe_float_convert(value, default):
            """Safely convert value to float, return default if conversion fails"""
            try:
                if value is None or value == '' or str(value).strip() == '':
                    return float(default)
                return float(value)
            except (ValueError, TypeError):
                return float(default)
        
        # Get values with fallback and convert to float
        alt_raw = row.get('altitude', row.get('Altitude', row.get('alt', row.get('Alt', self.alt_data[-1]))))
        temp_raw = row.get('temperature', row.get('Temperature', row.get('temp', row.get('Temp', self.temp_data[-1]))))
        pressure_raw = row.get('pressure', row.get('Pressure', row.get('press', row.get('Press', self.pressure_data[-1]))))
        humidity_raw = row.get('humidity', row.get('Humidity', row.get('hum', row.get('Hum', self.humidity_data[-1]))))
        
        # Convert to safe float values
        new_alt = safe_float_convert(alt_raw, self.alt_data[-1])
        new_temp = safe_float_convert(temp_raw, self.temp_data[-1])
        new_pressure = safe_float_convert(pressure_raw, self.pressure_data[-1])
        new_humidity = safe_float_convert(humidity_raw, self.humidity_data[-1])
        
        # Update data arrays with proper numeric validation
        self.alt_data = self.alt_data[1:] + [new_alt]
        self.temp_data = self.temp_data[1:] + [new_temp]
        self.pressure_data = self.pressure_data[1:] + [new_pressure]
        self.humidity_data = self.humidity_data[1:] + [new_humidity]
        
        # Ensure all data is numeric before plotting
        try:
            # Convert to lists of floats to ensure compatibility with pyqtgraph
            alt_data_clean = [float(x) for x in self.alt_data]
            temp_data_clean = [float(x) for x in self.temp_data]
            pressure_data_clean = [float(x) for x in self.pressure_data]
            humidity_data_clean = [float(x) for x in self.humidity_data]
            
            # Update plots with clean numeric data
            self.alt_curve.setData(self.x_data, alt_data_clean)
            self.temp_curve.setData(self.x_data, temp_data_clean)
            self.pressure_curve.setData(self.x_data, pressure_data_clean)
            self.humidity_curve.setData(self.x_data, humidity_data_clean)
            
        except (ValueError, TypeError) as e:
            print(f"⚠️ Data conversion error in CSV update: {e}")
            # Keep previous data if conversion fails
        
        self.csv_index += 1
    
    def start_csv_simulation(self, dataframe):
        """Start simulation using data from loaded CSV."""
        self.csv_data = dataframe
        self.csv_index = 0
        self.data_mode = "csv"
        
        # Show detailed information about loaded CSV
        duration = "Unknown"
        if 'mission_time' in dataframe.columns and not dataframe['mission_time'].empty:
            duration_sec = dataframe['mission_time'].max()
            duration = f"{duration_sec/60:.1f}min" if duration_sec > 60 else f"{duration_sec:.0f}s"
        
        self.status_label.setText(f"📊 CSV Simulation: {len(dataframe)} points, Duration: {duration}")
        self.status_label.setStyleSheet("""
            QLabel {
                background-color: #27ae60;
                color: white;
                padding: 8px;
                border-radius: 5px;
                font-weight: bold;
                font-size: 12px;
            }
        """)
        
        # Initialize graphs with CSV data immediately
        self._initialize_csv_data()
        
        print(f"📊 CSV simulation started with {len(dataframe)} data points (Duration: {duration})")
    
    def _initialize_csv_data(self):
        """Initialize graphs with CSV data to show values immediately"""
        if self.csv_data is not None and len(self.csv_data) > 0:
            # Load first few data points to populate the graphs
            points_to_load = min(len(self.csv_data), self.data_points)
            
            new_alt_data = []
            new_temp_data = []
            new_pressure_data = []
            new_humidity_data = []
            
            # Helper function for safe conversion (same as in _update_from_csv)
            def safe_float_convert(value, default):
                """Safely convert value to float, return default if conversion fails"""
                try:
                    if value is None or value == '' or str(value).strip() == '':
                        return float(default)
                    return float(value)
                except (ValueError, TypeError):
                    return float(default)
            
            for i in range(points_to_load):
                row = self.csv_data.iloc[i]
                
                # Extract data with comprehensive mapping and safe conversion
                alt_raw = row.get('altitude', row.get('Altitude', row.get('alt', 0)))
                temp_raw = row.get('temperature', row.get('Temperature', row.get('temp', 25)))
                pressure_raw = row.get('pressure', row.get('Pressure', row.get('press', 1013)))
                humidity_raw = row.get('humidity', row.get('Humidity', row.get('hum', 40)))
                
                alt_val = safe_float_convert(alt_raw, 0)
                temp_val = safe_float_convert(temp_raw, 25)
                pressure_val = safe_float_convert(pressure_raw, 1013)
                humidity_val = safe_float_convert(humidity_raw, 40)
                
                new_alt_data.append(alt_val)
                new_temp_data.append(temp_val)
                new_pressure_data.append(pressure_val)
                new_humidity_data.append(humidity_val)
            
            # Fill remaining points with last values if needed
            while len(new_alt_data) < self.data_points:
                new_alt_data.append(new_alt_data[-1] if new_alt_data else 0)
                new_temp_data.append(new_temp_data[-1] if new_temp_data else 25)
                new_pressure_data.append(new_pressure_data[-1] if new_pressure_data else 1013)
                new_humidity_data.append(new_humidity_data[-1] if new_humidity_data else 40)
            
            # Update data arrays
            self.alt_data = new_alt_data
            self.temp_data = new_temp_data
            self.pressure_data = new_pressure_data
            self.humidity_data = new_humidity_data
            
            # Update graphs immediately
            self.alt_curve.setData(self.x_data, self.alt_data)
            self.temp_curve.setData(self.x_data, self.temp_data)
            self.pressure_curve.setData(self.x_data, self.pressure_data)
            self.humidity_curve.setData(self.x_data, self.humidity_data)
            
            # Show last values loaded
            if new_alt_data:
                last_alt = new_alt_data[-1]
                last_temp = new_temp_data[-1]
                last_pressure = new_pressure_data[-1] 
                last_humidity = new_humidity_data[-1]
                print(f"📊 Initialized graphs with CSV data: Alt={last_alt}, Temp={last_temp}, Press={last_pressure}, Hum={last_humidity}")
    
    def stop_csv_simulation(self):
        """Stop CSV simulation and return to waiting mode."""
        self.data_mode = "waiting"
        self.csv_data = None
        self.csv_index = 0
        self.status_label.setText("📡 Waiting for XBee Connection...")
        self.status_label.setStyleSheet("""
            QLabel {
                background-color: #f39c12;
                color: white;
                padding: 8px;
                border-radius: 5px;
                font-weight: bold;
                font-size: 12px;
            }
        """)
        print("⏸️ Stopped CSV simulation - waiting for XBee data")
    
    def start_xbee_mode(self, port_info=""):
        """Switch to XBee telemetry mode."""
        self.data_mode = "xbee"
        self.status_label.setText(f"📡 Live XBee Telemetry ({port_info})")
        self.status_label.setStyleSheet("""
            QLabel {
                background-color: #2ecc71;
                color: white;
                padding: 8px;
                border-radius: 5px;
                font-weight: bold;
                font-size: 12px;
            }
        """)
        print(f"📡 XBee telemetry mode started on {port_info}")
    
    def stop_xbee_mode(self):
        """Stop XBee mode and return to waiting."""
        self.data_mode = "waiting"
        self.xbee_data = None
        self.status_label.setText("📡 XBee Disconnected - Waiting...")
        self.status_label.setStyleSheet("""
            QLabel {
                background-color: #e74c3c;
                color: white;
                padding: 8px;
                border-radius: 5px;
                font-weight: bold;
                font-size: 12px;
            }
        """)
        print("📡 XBee disconnected")
    
    def update_xbee_data(self, data):
        """Update with new XBee telemetry data."""
        self.xbee_data = data

