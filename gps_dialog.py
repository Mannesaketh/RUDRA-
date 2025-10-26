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
        
        # Title
        title = QLabel("🛰️ Global GPS Tracking - CanSat Real-time Position")
        title.setStyleSheet("font-size: 18px; font-weight: bold; color: #5dade2; padding: 10px;")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(title)
        
        # GPS Status Panel
        status_frame = QFrame()
        status_layout = QHBoxLayout()
        
        # Satellite info
        self.sat_label = QLabel("📡 Satellites: 0")
        self.sat_label.setStyleSheet("color: #e74c3c; font-size: 13px;")
        
        # Latitude info
        self.lat_label = QLabel(f"📍 Latitude: {self.current_latitude:.6f}°")
        self.lat_label.setStyleSheet("color: #2ecc71; font-size: 13px;")
        
        # Longitude info
        self.lon_label = QLabel(f"📍 Longitude: {self.current_longitude:.6f}°")
        self.lon_label.setStyleSheet("color: #2ecc71; font-size: 13px;")
        
        # Velocity info
        self.vel_label = QLabel("🚀 Velocity: 0.00 m/s")
        self.vel_label.setStyleSheet("color: #f39c12; font-size: 13px;")
        
        status_layout.addWidget(self.sat_label)
        status_layout.addWidget(self.lat_label)
        status_layout.addWidget(self.lon_label)
        status_layout.addWidget(self.vel_label)
        status_layout.addStretch()
        
        status_frame.setLayout(status_layout)
        layout.addWidget(status_frame)
        
        # Web view for map
        if PLOTLY_AVAILABLE:
            self.web_view = QWebEngineView()
            layout.addWidget(self.web_view)
            self.update_map()
        else:
            fallback_label = QLabel("⚠️ Plotly not available. Install with: pip install plotly")
            fallback_label.setStyleSheet("color: #e74c3c; font-size: 14px;")
            fallback_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
            layout.addWidget(fallback_label)
        
        # Control buttons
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
        """Update GPS data from parent telemetry"""
        try:
            if self.parent():
                # Try to get GPS data from parent telemetry
                parent = self.parent()
                if hasattr(parent, 'gps_latitude') and hasattr(parent, 'gps_longitude'):
                    lat = parent.gps_latitude
                    lon = parent.gps_longitude
                    vel = parent.gps_velocity if hasattr(parent, 'gps_velocity') else 0.0
                    
                    # Update if valid coordinates
                    if lat != 0.0 and lon != 0.0:
                        self.current_latitude = lat
                        self.current_longitude = lon
                        self.current_velocity = vel
                        
                        # Add to history
                        self.gps_history.append({
                            "lat": lat,
                            "lon": lon,
                            "vel": vel
                        })
                        
                        # Keep last 100 points
                        if len(self.gps_history) > 100:
                            self.gps_history.pop(0)
                        
                        # Update status labels
                        self.lat_label.setText(f"📍 Latitude: {lat:.6f}°")
                        self.lon_label.setText(f"📍 Longitude: {lon:.6f}°")
                        self.vel_label.setText(f"🚀 Velocity: {vel:.2f} m/s")
                        
                        # Estimate satellites (mock - would come from GPS module)
                        if lat != 0 and lon != 0:
                            self.satellites_connected = 8  # Typical GPS connection
                            self.sat_label.setText(f"📡 Satellites: {self.satellites_connected}")
                            self.sat_label.setStyleSheet("color: #2ecc71; font-size: 13px;")
                        
                        # Auto-refresh map every 10 updates
                        if len(self.gps_history) % 10 == 0:
                            self.update_map()
        except Exception as e:
            pass  # Silently handle errors

    def center_on_current_position(self):
        """Re-center map on current CanSat position"""
        self.update_map()

    def update_map(self):
        """Create world map with GPS tracking and India focus"""
        if not PLOTLY_AVAILABLE:
            return
        
        # Use history if available, otherwise use current position
        if len(self.gps_history) > 0:
            lats = [p["lat"] for p in self.gps_history]
            lons = [p["lon"] for p in self.gps_history]
        else:
            lats = [self.current_latitude]
            lons = [self.current_longitude]
        
        # Create map figure with satellite style
        fig = go.Figure()
        
        # Add flight path if multiple points
        if len(lats) > 1:
            fig.add_trace(go.Scattermapbox(
                lat=lats,
                lon=lons,
                mode='lines+markers',
                marker=dict(size=8, color='#3498db', opacity=0.7),
                line=dict(width=2, color='#3498db'),
                text=[f"Point {i+1}" for i in range(len(lats))],
                hovertemplate='<b>%{text}</b><br>Lat: %{lat:.6f}<br>Lon: %{lon:.6f}<extra></extra>',
                name='Flight Path'
            ))
        
        # Add current position (last point) with larger marker
        fig.add_trace(go.Scattermapbox(
            lat=[lats[-1]],
            lon=[lons[-1]],
            mode='markers',
            marker=dict(
                size=20,
                color='#e74c3c',
                symbol='circle',
                allowoverlap=True
            ),
            text=[f'CanSat Position<br>Lat: {lats[-1]:.6f}°<br>Lon: {lons[-1]:.6f}°<br>Vel: {self.current_velocity:.2f} m/s'],
            hovertemplate='<b>🛰️ Current CanSat Position</b><br>%{text}<extra></extra>',
            name='Current Position'
        ))
        
        # Add launch site marker (first point)
        if len(lats) > 1:
            fig.add_trace(go.Scattermapbox(
                lat=[lats[0]],
                lon=[lons[0]],
                mode='markers',
                marker=dict(size=15, color='#2ecc71', symbol='circle'),
                text=['Launch Site'],
                hovertemplate='<b>🚀 Launch Site</b><br>Lat: %{lat:.6f}<br>Lon: %{lon:.6f}<extra></extra>',
                name='Launch Site'
            ))
        
        # Determine zoom level based on position
        # Check if in India region
        in_india = (6 <= lats[-1] <= 36) and (68 <= lons[-1] <= 97)
        
        if in_india:
            zoom_level = 12  # Close-up for India locations
        else:
            zoom_level = 2  # World view for other locations
        
        # Update layout with satellite style map
        fig.update_layout(
            mapbox=dict(
                style='open-street-map',  # OpenStreetMap - no API key needed
                center=dict(lat=lats[-1], lon=lons[-1]),
                zoom=zoom_level
            ),
            margin=dict(l=0, r=0, t=30, b=0),
            height=700,
            showlegend=True,
            legend=dict(
                bgcolor='rgba(28, 37, 46, 0.8)',
                font=dict(color='#ecf0f1', size=11),
                bordercolor='#34495e',
                borderwidth=1
            ),
            title=dict(
                text=f'🌍 Global GPS Tracking - Satellites: {self.satellites_connected}',
                font=dict(color='#5dade2', size=16),
                x=0.5,
                xanchor='center'
            )
        )
        
        # Save to temp file and display
        if self.temp_file:
            try:
                os.unlink(self.temp_file)
            except:
                pass
        
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.html') as f:
            self.temp_file = f.name
            f.write(fig.to_html(include_plotlyjs='cdn'))
        
        self.web_view.setUrl(QUrl.fromLocalFile(self.temp_file))

    def closeEvent(self, event):
        """Cleanup on close"""
        self.refresh_timer.stop()
        if self.temp_file:
            try:
                os.unlink(self.temp_file)
            except:
                pass
        super().closeEvent(event)