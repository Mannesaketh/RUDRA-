# RUDRA Ground Station 🚀

A comprehensive ground station GUI for rocket telemetry monitoring, control, and data visualization built with PyQt6.

![RUDRA Ground Station](assets/rudra_logo.png)

## 📋 Table of Contents
- [Features](#features)
- [System Requirements](#system-requirements)
- [Installation](#installation)
- [Usage](#usage)
- [Project Structure](#project-structure)
- [Technologies Used](#technologies-used)
- [Communication Protocols](#communication-protocols)
- [Contributing](#contributing)
- [License](#license)

## ✨ Features

### 🎮 Core Functionality
- **Real-time Telemetry Monitoring**: Live data visualization with auto-scaling plots
- **XBee Wireless Communication**: Bidirectional control and data transmission
- **CSV Data Playback**: Simulate missions using CSV data files
- **Mission Stage Tracking**: Visual progress bar with 7 mission stages
- **GPS Tracking**: Real-time location monitoring and visualization
- **Control Panel**: Remote system and sensor power management

### 📊 Data Visualization
- **4 Real-time Plots**:
  - Altitude vs Time
  - Temperature vs Time
  - Pressure vs Time
  - Humidity vs Time
- **Auto-scaling Y-axis** for optimal data display
- **System Dials**: Visual gauges for quick status checks

### 🎛️ Telemetry Dashboard
- **Flight Panel**: Altitude, Temperature, Pressure, Battery, Light sensors
- **Packet Counter**: Track received data packets
- **Connection Status**: Real-time XBee connection monitoring
- **Mission Timer**: Elapsed time since mission start
- **4 Full-Scale Dialog Views**:
  - Control Panel (1400x850)
  - GPS Tracking (1400x850)
  - CSV Viewer (1400x850)
  - Mission Logs (1400x850)

### 🔌 Communication Options
1. **XBee Wireless**: 
   - Multiple COM port support (COM3-COM11)
   - Configurable baud rates
   - Bidirectional command transmission
   
2. **CSV Playback**:
   - Auto-commit and playback
   - 1-second interval updates
   - Full telemetry integration

3. **WebSocket (Optional)**:
   - Real-time web-based monitoring
   - Remote access capability

## 💻 System Requirements

### Hardware
- Windows 10/11 (64-bit)
- 4GB RAM minimum (8GB recommended)
- XBee Module (for wireless communication)
- USB-to-Serial adapter (if using XBee)

### Software
- Python 3.10 or higher
- PyQt6
- Additional Python packages (see Installation)

## 📦 Installation

### 1. Clone the Repository
```bash
git clone https://github.com/Mannesaketh/RUDRA-GUI.git
cd RUDRA-GUI
```

### 2. Install Dependencies
```bash
pip install PyQt6
pip install pyqtgraph
pip install pyserial
pip install digi-xbee
pip install pandas
pip install numpy
pip install Pillow
```

Or install all at once:
```bash
pip install PyQt6 pyqtgraph pyserial digi-xbee pandas numpy Pillow
```

### 3. Run the Application
```bash
python main.py
```

Or use the batch file (Windows):
```bash
run_gui.bat
```

## 🚀 Usage

### Starting the Application
1. Run `python main.py`
2. Enter password: `rudra`, `RUDRA`, or `Rudra`
3. Main dashboard will open

### Connecting XBee
1. Click **CONNECT** button in top-right
2. Select **XBee Wireless**
3. Choose COM port (or use manual selection: COM8-COM11)
4. Select baud rate (default: 9600)
5. Click **Connect**

### CSV Playback
1. Click **CONNECT** button
2. Select **Load CSV File**
3. Choose your CSV file
4. Data will auto-play with 1-second intervals

### Control Panel
1. Click **CONTROL** button in telemetry panel
2. Full-scale control dialog opens (1400x850)
3. Features:
   - System Power ON/OFF
   - Sensor Power ON/OFF
   - Custom command interface
   - Real-time sensor readings
   - Refresh and Calibrate buttons

### Viewing Plots
- Navigate to **PLOTTING** tab
- View 4 real-time plots with auto-scaling
- Data updates automatically from XBee or CSV

### Mission Logs
1. Click **MISSION LOGS** button
2. View mission stage progress bar
3. 7 stages: START_TEST → LAUNCH → ASCEND → SEPARATE_PAYLOAD → BEGIN_DESCENT → DEPLOY_AEROBRAKE → LAND
4. Auto-advances every 3 seconds

## 📁 Project Structure

```
RUDRA-GUI/
├── main.py                      # Application entry point
├── control.py                   # Login window
├── dashboard1.py                # Main dashboard window
├── telemetry1.py                # Telemetry panel with 4 dialog buttons
├── mission_stagebar.py          # Mission stage visualization
├── utils.py                     # Utility functions (safe_pixmap)
├── data_logger.py               # CSV data logging
├── sensor_predictor.py          # Data prediction/simulation
├── xbee_comm.py                 # XBee communication handler
├── xbee_dialog.py               # XBee connection dialogs
├── input_source_dialog.py       # CSV/XBee selection dialog
├── xbee_simulator.py            # XBee testing simulator
├── websocket_client.py          # WebSocket client (optional)
├── websocket_server.py          # WebSocket server (optional)
├── assets/
│   └── rudra_logo.png           # Application logo
├── tabs/
│   ├── plottab.py               # Real-time plotting tab
│   ├── csvtab.py                # CSV data management
│   ├── csv_dialog.py            # CSV viewer dialog
│   ├── systemdials.py           # System gauge dials
│   ├── gps_dialog.py            # GPS tracking dialog
│   ├── log_dialog.py            # Mission logs dialog
│   ├── gpstab.py                # GPS visualization tab
│   └── visualtab.py             # Additional visualization
├── sensor_data.csv              # Logged sensor data
├── realistic_mission.csv        # Sample mission data
├── sample_telemetry.csv         # Sample telemetry data
├── telemetry_template.csv       # CSV template
└── README.md                    # This file
```

## 🛠️ Technologies Used

### Framework & GUI
- **PyQt6**: Modern Qt6 bindings for Python
- **pyqtgraph**: Fast real-time plotting library

### Communication
- **pyserial**: Serial port communication
- **digi-xbee**: XBee Python library for wireless communication
- **websocket (optional)**: Web-based remote monitoring

### Data Processing
- **pandas**: CSV data manipulation
- **numpy**: Numerical computations
- **Pillow**: Image processing for logos

### Design Patterns
- **MVC Architecture**: Separation of concerns
- **Signal/Slot Pattern**: Qt event handling
- **Observer Pattern**: Real-time data updates

## 📡 Communication Protocols

### XBee Commands
The system sends the following commands to the rocket:
- `SYS_PWR_ON` / `SYS_PWR_OFF` - System power control
- `SENSOR_PWR_ON` / `SENSOR_PWR_OFF` - Sensor power control
- `REFRESH_SENSORS` - Request fresh sensor readings
- `CALIBRATE_SENSORS` - Initiate sensor calibration
- Custom commands via text interface

### CSV Data Format
Expected CSV columns:
```csv
timestamp,altitude,temperature,pressure,humidity,battery,light
0.0,0.0,25.0,101325.0,45.0,12.6,350
1.0,10.5,24.8,101200.0,46.0,12.5,355
...
```

### XBee Configuration
- **Baud Rate Options**: 9600, 19200, 38400, 57600, 115200
- **Data Format**: JSON or comma-separated values
- **Auto-detection**: Scans COM3-COM11
- **Manual Selection**: Fallback for undetected ports

## 🎨 UI Features

### Color Scheme
- **Primary**: Blue (#3498db)
- **Success**: Green (#27ae60)
- **Warning**: Orange (#f39c12)
- **Danger**: Red (#e74c3c)
- **Dark Background**: #1c252e
- **Light Background**: #e8f4f8

### Dialog Specifications
All telemetry dialogs use consistent sizing:
- **Position**: (100, 50)
- **Size**: 1400 x 850 pixels
- **Style**: Modern flat design with rounded corners

## 📈 Performance

- **Update Rate**: 1 Hz (1 second intervals)
- **Plot Refresh**: Real-time with auto-ranging
- **Memory Usage**: ~150-200 MB typical
- **CSV Playback**: Supports files up to 10,000 rows

## 🔧 Configuration

### Passwords
Default passwords (defined in `control.py`):
- `rudra`
- `RUDRA`
- `Rudra`

### COM Port Range
Auto-scanned ports: COM3 to COM7
Manual fallback: COM8 to COM11

## 🐛 Troubleshooting

### XBee Connection Issues
1. Check COM port availability in Device Manager
2. Verify XBee module is powered
3. Try different baud rates
4. Use manual port selection

### CSV Playback Issues
1. Ensure CSV has correct column headers
2. Check for proper timestamp format
3. Verify file is not corrupted

### Display Issues
1. Update graphics drivers
2. Check screen resolution (minimum 1920x1080 recommended)
3. Verify PyQt6 installation

## 📝 Development Notes

### Recent Updates
- ✅ Rebranded from ASTRA to RUDRA
- ✅ Removed logo from dashboard header
- ✅ Removed received parameters display panel
- ✅ Standardized all dialogs to 1400x850
- ✅ Improved logo scaling with aspect ratio preservation
- ✅ Added MissionStageBar to Mission Logs

### Future Enhancements
- [ ] 3D trajectory visualization
- [ ] Multi-rocket support
- [ ] Cloud data storage
- [ ] Mobile app companion
- [ ] Advanced analytics dashboard

## 👥 Contributing

Contributions are welcome! Please follow these steps:

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 👨‍💻 Author

**Mannesaketh**
- GitHub: [@Mannesaketh](https://github.com/Mannesaketh)
- Repository: [RUDRA-GUI](https://github.com/Mannesaketh/RUDRA-GUI)

## 🙏 Acknowledgments

- PyQt6 Development Team
- Digi International for XBee libraries
- pyqtgraph contributors
- Open-source community

---

**⭐ Star this repository if you find it helpful!**

For questions or support, please open an issue on GitHub.
