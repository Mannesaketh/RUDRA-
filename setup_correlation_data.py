import pandas as pd
import numpy as np
from datetime import datetime

# Create sample sensor data
print("Creating sample sensor data for correlation analysis test...")

data = {
    'Timestamp': [datetime.now().strftime('%Y-%m-%d %H:%M:%S') for _ in range(30)],
    'Mission Time (s)': list(range(30)),
    'Temperature (°C)': [20 + i * 0.5 + np.random.normal(0, 0.5) for i in range(30)],
    'Humidity (%)': [50 - i * 0.3 + np.random.normal(0, 2) for i in range(30)],
    'Altitude (m)': [i * 20 + np.random.normal(0, 5) for i in range(30)],
    'Pressure (hPa)': [1013 - i * 2 + np.random.normal(0, 1) for i in range(30)],
    'GPS Latitude': [40.7128 + i * 0.0001 for i in range(30)],
    'GPS Longitude': [-74.0060 + i * 0.0001 for i in range(30)],
    'Signal Strength (%)': [100 - i * 1.5 + np.random.normal(0, 5) for i in range(30)],
    'Battery (%)': [100 - i * 0.5 + np.random.normal(0, 1) for i in range(30)],
    'CPU Usage (%)': [30 + np.random.normal(0, 10) for _ in range(30)]
}

df = pd.DataFrame(data)
df.to_csv('sensor_data.csv', index=False)

print("✅ Sample sensor data created successfully!")
print(f"📊 Created {len(df)} data points")
print("🔧 Correlation analysis is now ready to use in the GUI!")
print("\nTo use correlation analysis:")
print("1. Open the application")
print("2. Go to the 'Correlation Analysis' tab")
print("3. Click 'Auto-Detect Data'")
print("4. Click 'Analyze Correlations'")
print("\nThe correlation analysis will show relationships between different sensor parameters.")