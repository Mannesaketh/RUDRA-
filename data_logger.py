import csv
import os
from datetime import datetime
from PyQt6.QtCore import QObject, QTimer, pyqtSignal
import random
import shutil
import pandas as pd


class DataLogger(QObject):
    """
    Collects and stores sensor parameters to a CSV file.
    Supports both XBee real-time data and simulated data.
    Can also import and commit user-uploaded CSV files.
    Parameters: Mission Time, Altitude, Acceleration, Temperature, Pressure, 
                Battery, Comm, GPS Alt, Latitude, Longitude, Velocity, Comm Redundant
    """
    
    data_updated = pyqtSignal(dict)  # Signal to emit updated data
    csv_imported = pyqtSignal(str)  # Signal when CSV is imported and committed
    
    def __init__(self, csv_filename="sensor_data.csv"):
        super().__init__()
        
        # CSV file setup
        self.csv_filename = csv_filename
        self.csv_path = os.path.join(os.path.dirname(__file__), csv_filename)
        
        # Data storage
        self.data_buffer = []
        self.mission_start_time = datetime.now()
        self.is_logging = False
        
        # Initialize CSV file with headers
        self._initialize_csv()
        
        # Timer for data collection (every 1 second) - DO NOT AUTO-START
        self.collection_timer = QTimer()
        self.collection_timer.timeout.connect(self.collect_data)
        
        # Current sensor values
        self.current_data = {
            'mission_time': 0,
            'altitude': 0.0,
            'acceleration': 0.0,
            'temperature': 25.0,
            'pressure': 1013.0,
            'battery': 100.0,
            'comm': 100.0,
            'light_intensity': 0.0,
            'gps_altitude': 0.0,
            'latitude': 17.3850,
            'longitude': 78.4867,
            'velocity': 0.0,
            'comm_redundant': 100.0
        }
    
    def _initialize_csv(self):
        """Create CSV file with headers if it doesn't exist."""
        if not os.path.exists(self.csv_path):
            with open(self.csv_path, 'w', newline='', encoding='utf-8') as csvfile:
                writer = csv.writer(csvfile)
                writer.writerow([
                    'Timestamp',
                    'Mission_Time_s',
                    'Altitude_m',
                    'Accel_m_s2',
                    'Temp_C',
                    'Pressure_Pa',
                    'Battery_pct',
                    'Comm_pct',
                    'Light_lux',
                    'GPS_Alt_m',
                    'Latitude_deg',
                    'Longitude_deg',
                    'Velocity_m_s',
                    'Comm_R_pct'
                ])
    
    def log_xbee_data(self, xbee_data):
        """Log XBee telemetry data to CSV"""
        if not self.is_logging:
            return
        
        # Update current data with XBee data
        self.current_data.update({
            'mission_time': xbee_data.get('mission_time', 0),
            'altitude': xbee_data.get('altitude', 0.0),
            'acceleration': xbee_data.get('acceleration', 0.0),
            'temperature': xbee_data.get('temperature', 0.0),
            'pressure': xbee_data.get('pressure', 0.0),
            'battery': xbee_data.get('battery', 0.0),
            'comm': xbee_data.get('signal_strength', 0.0),
            'light_intensity': xbee_data.get('light_intensity', xbee_data.get('light', 0.0)),
            'gps_altitude': xbee_data.get('gps_altitude', 0.0),
            'latitude': xbee_data.get('gps_lat', 0.0),
            'longitude': xbee_data.get('gps_lon', 0.0),
            'velocity': xbee_data.get('velocity', 0.0),
            'comm_redundant': xbee_data.get('comm_redundant', 0.0)
        })
        
        # Write to CSV
        self._write_data_to_csv()
        
        # Emit signal with updated data
        self.data_updated.emit(self.current_data.copy())
    
    def collect_data(self):
        """Collect sensor data every second (for simulation mode)"""
        if not self.is_logging:
            return
            
        # Calculate mission time in seconds
        elapsed = (datetime.now() - self.mission_start_time).total_seconds()
        self.current_data['mission_time'] = int(elapsed)
        
        # Simulate sensor data updates
        self.current_data['temperature'] = max(-20, min(85, 
            self.current_data['temperature'] + random.uniform(-1, 1)))
        self.current_data['altitude'] = max(0, min(1200, 
            self.current_data['altitude'] + random.uniform(-5, 5)))
        self.current_data['pressure'] = max(800, min(1100, 
            self.current_data['pressure'] + random.uniform(-1, 1)))
        self.current_data['acceleration'] = random.uniform(-5, 15)
        self.current_data['battery'] = max(0, min(100, 
            self.current_data['battery'] - random.uniform(0, 0.01)))
        self.current_data['comm'] = max(0, min(100, 
            self.current_data['comm'] + random.uniform(-3, 3)))
        self.current_data['light_intensity'] = max(0, min(100000,
            self.current_data['light_intensity'] + random.uniform(-100, 100)))
        self.current_data['gps_altitude'] = max(0, 
            self.current_data['gps_altitude'] + random.uniform(-3, 3))
        self.current_data['latitude'] = self.current_data['latitude'] + random.uniform(-0.0001, 0.0001)
        self.current_data['longitude'] = self.current_data['longitude'] + random.uniform(-0.0001, 0.0001)
        self.current_data['velocity'] = max(0, min(100, 
            abs(self.current_data['velocity'] + random.uniform(-2, 2))))
        self.current_data['comm_redundant'] = max(0, min(100, 
            self.current_data['comm_redundant'] + random.uniform(-2, 2)))
        
        # Write to CSV
        self._write_data_to_csv()
        
        # Emit signal with updated data
        self.data_updated.emit(self.current_data.copy())
    
    def _write_data_to_csv(self):
        """Write current data to CSV file"""
        timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        
        data_row = [
            timestamp,
            self.current_data['mission_time'],
            f"{self.current_data['altitude']:.2f}",
            f"{self.current_data['acceleration']:.2f}",
            f"{self.current_data['temperature']:.2f}",
            f"{self.current_data['pressure']:.2f}",
            f"{self.current_data['battery']:.2f}",
            f"{self.current_data['comm']:.2f}",
            f"{self.current_data['light_intensity']:.2f}",
            f"{self.current_data['gps_altitude']:.2f}",
            f"{self.current_data['latitude']:.6f}",
            f"{self.current_data['longitude']:.6f}",
            f"{self.current_data['velocity']:.2f}",
            f"{self.current_data['comm_redundant']:.2f}"
        ]
        
        with open(self.csv_path, 'a', newline='', encoding='utf-8') as csvfile:
            writer = csv.writer(csvfile)
            writer.writerow(data_row)
    
    def get_csv_path(self):
        """Return the full path to the CSV file."""
        return self.csv_path
    
    def get_current_data(self):
        """Return the current sensor data."""
        return self.current_data.copy()
    
    def download_csv(self, destination_path):
        """Copy CSV file to specified destination for download"""
        try:
            if os.path.exists(self.csv_path):
                shutil.copy2(self.csv_path, destination_path)
                return True
            return False
        except Exception as e:
            print(f"Error downloading CSV: {e}")
            return False
    
    def stop(self):
        """Stop the data collection timer."""
        self.is_logging = False
        if self.collection_timer.isActive():
            self.collection_timer.stop()
            print("🛑 Data logger stopped")
    
    def start(self):
        """Start the data collection timer."""
        self.is_logging = True
        if not self.collection_timer.isActive():
            self.collection_timer.start(1000)
            print("▶️ Data logger started")
    
    def reset_csv(self):
        """Clear the CSV file and reinitialize with headers."""
        if os.path.exists(self.csv_path):
            os.remove(self.csv_path)
        self._initialize_csv()
        self.mission_start_time = datetime.now()
    
    def import_csv_file(self, source_csv_path):
        """
        Import and commit data from user-uploaded CSV file to the data logger.
        This merges the uploaded CSV data into the main sensor_data.csv file.
        
        Args:
            source_csv_path (str): Path to the user's CSV file
            
        Returns:
            bool: True if successful, False otherwise
        """
        try:
            # Read the uploaded CSV file
            df = pd.read_csv(source_csv_path)
            
            print(f"📥 Importing CSV file: {source_csv_path}")
            print(f"   Rows: {len(df)}, Columns: {len(df.columns)}")
            
            # Map common column names to our standard format
            column_mapping = {
                # Time columns
                'time': 'Mission_Time_s',
                'mission_time': 'Mission_Time_s',
                'Mission Time': 'Mission_Time_s',
                'Mission_Time': 'Mission_Time_s',
                
                # Altitude columns
                'altitude': 'Altitude_m',
                'Altitude': 'Altitude_m',
                'alt': 'Altitude_m',
                
                # Acceleration
                'acceleration': 'Accel_m_s2',
                'Acceleration': 'Accel_m_s2',
                'accel': 'Accel_m_s2',
                
                # Temperature
                'temperature': 'Temp_C',
                'Temperature': 'Temp_C',
                'temp': 'Temp_C',
                
                # Pressure
                'pressure': 'Pressure_Pa',
                'Pressure': 'Pressure_Pa',
                
                # Battery
                'battery': 'Battery_pct',
                'Battery': 'Battery_pct',
                
                # Communication
                'comm': 'Comm_pct',
                'signal_strength': 'Comm_pct',
                'Signal Strength': 'Comm_pct',
                
                # Light intensity
                'light': 'Light_lux',
                'Light': 'Light_lux',
                'light_intensity': 'Light_lux',
                
                # GPS Altitude
                'gps_altitude': 'GPS_Alt_m',
                'gps_alt': 'GPS_Alt_m',
                'GPS Altitude': 'GPS_Alt_m',
                
                # Latitude
                'latitude': 'Latitude_deg',
                'Latitude': 'Latitude_deg',
                'lat': 'Latitude_deg',
                'gps_lat': 'Latitude_deg',
                
                # Longitude
                'longitude': 'Longitude_deg',
                'Longitude': 'Longitude_deg',
                'lon': 'Longitude_deg',
                'gps_lon': 'Longitude_deg',
                
                # Velocity
                'velocity': 'Velocity_m_s',
                'Velocity': 'Velocity_m_s',
                
                # Communication Redundant
                'comm_redundant': 'Comm_R_pct',
                'Comm Redundant': 'Comm_R_pct',
            }
            
            # Rename columns to standard format
            df_renamed = df.rename(columns=column_mapping)
            
            # Add timestamp column if not present
            if 'Timestamp' not in df_renamed.columns:
                # Generate timestamps based on mission time or sequential
                base_time = datetime.now()
                if 'Mission_Time_s' in df_renamed.columns:
                    df_renamed['Timestamp'] = df_renamed['Mission_Time_s'].apply(
                        lambda x: (base_time + pd.Timedelta(seconds=float(x))).strftime('%Y-%m-%d %H:%M:%S')
                    )
                else:
                    df_renamed['Timestamp'] = [
                        (base_time + pd.Timedelta(seconds=i)).strftime('%Y-%m-%d %H:%M:%S')
                        for i in range(len(df_renamed))
                    ]
            
            # Define expected columns in order
            expected_columns = [
                'Timestamp', 'Mission_Time_s', 'Altitude_m', 'Accel_m_s2',
                'Temp_C', 'Pressure_Pa', 'Battery_pct', 'Comm_pct', 'Light_lux',
                'GPS_Alt_m', 'Latitude_deg', 'Longitude_deg', 'Velocity_m_s', 'Comm_R_pct'
            ]
            
            # Fill missing columns with default values
            for col in expected_columns:
                if col not in df_renamed.columns:
                    if col == 'Timestamp':
                        df_renamed[col] = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
                    elif col == 'Mission_Time_s':
                        df_renamed[col] = range(len(df_renamed))
                    elif col in ['Latitude_deg', 'Longitude_deg']:
                        df_renamed[col] = 0.0
                    else:
                        df_renamed[col] = 0.0
            
            # Reorder columns to match expected format
            df_final = df_renamed[expected_columns]
            
            # Append to main CSV file (or create if doesn't exist)
            file_exists = os.path.exists(self.csv_path)
            
            # Write to CSV
            df_final.to_csv(
                self.csv_path,
                mode='a' if file_exists else 'w',
                header=not file_exists,
                index=False
            )
            
            rows_imported = len(df_final)
            print(f"✅ Successfully imported {rows_imported} rows to {self.csv_filename}")
            
            # Emit signal
            self.csv_imported.emit(f"Imported {rows_imported} rows from {os.path.basename(source_csv_path)}")
            
            return True
            
        except Exception as e:
            print(f"❌ Error importing CSV file: {e}")
            return False
    
    def merge_with_xbee_data(self, uploaded_csv_path):
        """
        Merge uploaded CSV data with ongoing XBee data collection.
        This allows pre-mission data to be combined with real-time data.
        
        Args:
            uploaded_csv_path (str): Path to uploaded CSV file
            
        Returns:
            bool: True if successful
        """
        try:
            # Stop logging temporarily
            was_logging = self.is_logging
            if was_logging:
                self.stop()
            
            # Import the uploaded CSV
            success = self.import_csv_file(uploaded_csv_path)
            
            # Resume logging if it was active
            if was_logging:
                self.start()
            
            if success:
                print(f"🔄 CSV data merged. XBee data will continue appending to file.")
            
            return success
            
        except Exception as e:
            print(f"❌ Error merging CSV with XBee data: {e}")
            return False
    
    def commit_csv_snapshot(self, destination_path=None):
        """
        Create a snapshot/backup of the current CSV file.
        Useful for committing data at specific mission milestones.
        
        Args:
            destination_path (str): Where to save the snapshot. 
                                   If None, creates timestamped file in same directory.
        
        Returns:
            str: Path to the committed file, or None if failed
        """
        try:
            if not os.path.exists(self.csv_path):
                print("⚠️ No CSV file to commit")
                return None
            
            # Generate destination path if not provided
            if destination_path is None:
                timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
                base_name = os.path.splitext(self.csv_filename)[0]
                destination_path = os.path.join(
                    os.path.dirname(self.csv_path),
                    f"{base_name}_committed_{timestamp}.csv"
                )
            
            # Copy the file
            shutil.copy2(self.csv_path, destination_path)
            
            print(f"💾 CSV snapshot committed to: {destination_path}")
            return destination_path
            
        except Exception as e:
            print(f"❌ Error committing CSV snapshot: {e}")
            return None
