import csv
import random

# --- Configuration ---
NUM_ROWS = 100
FILENAME = "simulation_data.csv"

# --- Parameter Ranges (min, max) ---
TEMP_RANGE = (0, 70)
PRESSURE_RANGE = (900, 1200)
HUMIDITY_RANGE = (0, 100)
ALTITUDE_RANGE = (0, 1200) # Altitude will climb from 0

# --- "Random Walk" Step Size (max change per step) ---
TEMP_STEP = 1.5       # Max +/- 1.5 degrees per step
PRESSURE_STEP = 5.0   # Max +/- 5.0 hPa per step
HUMIDITY_STEP = 3.0   # Max +/- 3.0 % per step
ALTITUDE_STEP = 15.0  # Max +15m per step (biased to increase)

# --- Initial Starting Values ---
current_data = {
    'mission_time': 0,
    'temperature': 25.0,
    'pressure': 1013.2,
    'humidity': 45.0,
    'altitude': 0.0
}

# --- Main Generation ---
print(f"Generating {NUM_ROWS} rows of simulation data...")

with open(FILENAME, 'w', newline='') as f:
    writer = csv.writer(f)
    
    # Write the header row
    headers = list(current_data.keys())
    writer.writerow(headers)
    
    for i in range(NUM_ROWS):
        if i > 0: # Don't modify on the first loop (write initial values)
            # Update mission time
            current_data['mission_time'] += 1

            # Update Temperature
            temp_change = random.uniform(-TEMP_STEP, TEMP_STEP)
            current_data['temperature'] += temp_change
            # Clamp value to its range
            current_data['temperature'] = max(TEMP_RANGE[0], min(TEMP_RANGE[1], current_data['temperature']))

            # Update Pressure
            pressure_change = random.uniform(-PRESSURE_STEP, PRESSURE_STEP)
            current_data['pressure'] += pressure_change
            current_data['pressure'] = max(PRESSURE_RANGE[0], min(PRESSURE_RANGE[1], current_data['pressure']))

            # Update Humidity
            humidity_change = random.uniform(-HUMIDITY_STEP, HUMIDITY_STEP)
            current_data['humidity'] += humidity_change
            current_data['humidity'] = max(HUMIDITY_RANGE[0], min(HUMIDITY_RANGE[1], current_data['humidity']))

            # Update Altitude (biased to go up)
            # random.uniform(-2.0, 15.0) means it can dip slightly but generally climbs
            altitude_change = random.uniform(-ALTITUDE_STEP / 7.5, ALTITUDE_STEP) 
            current_data['altitude'] += altitude_change
            current_data['altitude'] = max(ALTITUDE_RANGE[0], min(ALTITUDE_RANGE[1], current_data['altitude']))
        
        # Write the data row with rounded values
        writer.writerow([
            current_data['mission_time'],
            round(current_data['temperature'], 2),
            round(current_data['pressure'], 2),
            round(current_data['humidity'], 2),
            round(current_data['altitude'], 2)
        ])

print(f"✅ Success! Data saved to {FILENAME}")