from PyQt6.QtWidgets import QDialog, QVBoxLayout, QLabel, QHBoxLayout, QPushButton, QFrame
from PyQt6.QtCore import Qt, QUrl, QTimer
from PyQt6.QtWebEngineWidgets import QWebEngineView
import tempfile
import os

try:
    import plotly.express as px
    import plotly.graph_objects as go
    PLOTLY_AVAILABLE = True
except ImportError:
    PLOTLY_AVAILABLE = False


class GPSDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("🛰️ GPS Tracking - RUDRA Ground Station")
        self.setGeometry(100, 50, 1400, 900)
        self.setStyleSheet("""
            QDialog {
                background-color: #1c252e;
                color: #ecf0f1;
            }
            QLabel {
                color: #5dade2;
                font-size: 14px;
                font-weight: bold;
                padding: 5px;
            }
            QPushButton {
                background-color: #3498db;
                color: white;
                border: none;
                border-radius: 6px;
                padding: 10px 20px;
                font-weight: bold;
                font-size: 12px;
            }
            QPushButton:hover {
                background-color: #2980b9;
            }
            QFrame {
                background-color: #2c3e50;
                border: 1px solid #34495e;
                border-radius: 8px;
                padding: 10px;
            }
        """)
        
        # GPS tracking data
        self.gps_history = []
        self.current_latitude = 17.3850  # Default: Hyderabad
        self.current_longitude = 78.4867
        self.current_velocity = 0.0
        self.satellites_connected = 0
        self.temp_file = None
        
        # Auto-refresh timer
        self.refresh_timer = QTimer()
        self.refresh_timer.timeout.connect(self.update_gps_data)
        self.refresh_timer.start(2000)  # Update every 2 seconds
        
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout()
        
        title = QLabel("🛰️ Global GPS Tracking - CanSat Real-time Position")
        title.setStyleSheet("font-size: 18px; font-weight: bold; color: #5dade2; padding: 10px;")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(title)
        
        status_frame = QFrame()
        status_layout = QHBoxLayout()
        
        self.sat_label = QLabel("📡 Satellites: 0")
        self.sat_label.setStyleSheet("color: #e74c3c; font-size: 13px;")
        
        self.lat_label = QLabel(f"📍 Latitude: {self.current_latitude:.6f}°")
        self.lat_label.setStyleSheet("color: #2ecc71; font-size: 13px;")
        
        self.lon_label = QLabel(f"📍 Longitude: {self.current_longitude:.6f}°")
        self.lon_label.setStyleSheet("color: #2ecc71; font-size: 13px;")
        
        self.vel_label = QLabel("🚀 Velocity: 0.00 m/s")
        self.vel_label.setStyleSheet("color: #f39c12; font-size: 13px;")
        
        status_layout.addWidget(self.sat_label)
        status_layout.addWidget(self.lat_label)
        status_layout.addWidget(self.lon_label)
        status_layout.addWidget(self.vel_label)
        status_layout.addStretch()
        
        status_frame.setLayout(status_layout)
        layout.addWidget(status_frame)
        
        if PLOTLY_AVAILABLE:
            self.web_view = QWebEngineView()
            layout.addWidget(self.web_view)
            self.update_map()
        else:
            fallback_label = QLabel("⚠️ Plotly not available. Install with: pip install plotly")
            fallback_label.setStyleSheet("color: #e74c3c; font-size: 14px;")
            fallback_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
            layout.addWidget(fallback_label)
        
        button_layout = QHBoxLayout()
        refresh_btn = QPushButton("🔄 Refresh Map")
        refresh_btn.clicked.connect(self.update_map)
        center_btn = QPushButton("🎯 Center on CanSat")
        center_btn.clicked.connect(self.center_on_current_position)
        close_btn = QPushButton("✖ Close")
        close_btn.clicked.connect(self.accept)
        
        button_layout.addWidget(refresh_btn)
        button_layout.addWidget(center_btn)
        button_layout.addStretch()
        button_layout.addWidget(close_btn)
        layout.addLayout(button_layout)
        
        self.setLayout(layout)

    def update_gps_data(self):
        try:
            if self.parent():
                parent = self.parent()
                if hasattr(parent, 'gps_latitude') and hasattr(parent, 'gps_longitude'):
                    lat = parent.gps_latitude
                    lon = parent.gps_longitude
                    vel = getattr(parent, 'gps_velocity', 0.0)
                    
                    if lat != 0.0 and lon != 0.0:
                        self.current_latitude = lat
                        self.current_longitude = lon
                        self.current_velocity = vel
                        
                        self.gps_history.append({"lat": lat, "lon": lon, "vel": vel})
                        if len(self.gps_history) > 100:
                            self.gps_history.pop(0)
                        
                        self.lat_label.setText(f"📍 Latitude: {lat:.6f}°")
                        self.lon_label.setText(f"📍 Longitude: {lon:.6f}°")
                        self.vel_label.setText(f"🚀 Velocity: {vel:.2f} m/s")
                        
                        self.satellites_connected = 8
                        self.sat_label.setText(f"📡 Satellites: {self.satellites_connected}")
                        self.sat_label.setStyleSheet("color: #2ecc71; font-size: 13px;")
                        
                        if len(self.gps_history) % 10 == 0:
                            self.update_map()
        except Exception:
            pass

    def center_on_current_position(self):
        self.update_map()

    def update_map(self):
        if not PLOTLY_AVAILABLE:
            return
        
        if len(self.gps_history) > 0:
            lats = [p["lat"] for p in self.gps_history]
            lons = [p["lon"] for p in self.gps_history]
        else:
            lats = [self.current_latitude]
            lons = [self.current_longitude]
        
        fig = go.Figure()
        
        if len(lats) > 1:
            fig.add_trace(go.Scattermapbox(
                lat=lats,
                lon=lons,
                mode='lines+markers',
                marker=dict(size=8, color='#3498db', opacity=0.7),
                line=dict(width=2, color='#3498db'),
                name='Flight Path'
            ))
        
        fig.add_trace(go.Scattermapbox(
            lat=[lats[-1]],
            lon=[lons[-1]],
            mode='markers',
            marker=dict(size=20, color='#e74c3c', symbol='circle'),
            name='Current Position'
        ))
        
        if len(lats) > 1:
            fig.add_trace(go.Scattermapbox(
                lat=[lats[0]],
                lon=[lons[0]],
                mode='markers',
                marker=dict(size=15, color='#2ecc71', symbol='circle'),
                name='Launch Site'
            ))
        
        fig.update_layout(
            mapbox=dict(
                style='open-street-map',
                center=dict(lat=lats[-1], lon=lons[-1]),
                zoom=12
            ),
            margin=dict(l=0, r=0, t=30, b=0),
            height=700
        )
        
        if self.temp_file:
            try:
                os.unlink(self.temp_file)
            except:
                pass
        
        # ✅ Fixed: ensure UTF-8 encoding
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.html', encoding='utf-8') as f:
            self.temp_file = f.name
            f.write(fig.to_html(include_plotlyjs='cdn'))
        
        self.web_view.setUrl(QUrl.fromLocalFile(self.temp_file))

    def closeEvent(self, event):
        self.refresh_timer.stop()
        if self.temp_file:
            try:
                os.unlink(self.temp_file)
            except:
                pass
        super().closeEvent(event)
