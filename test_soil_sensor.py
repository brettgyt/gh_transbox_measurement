"""
Soil Moisture Sensor Test and Calibration Helper
Shows raw ADC values from the sensor for calibration
"""

import board
import analogio
import time

print("\n" + "="*60)
print("Soil Moisture Sensor Calibration Test")
print("="*60)

# Initialize analog input on A0
print("\nInitializing soil sensor on pin A0...")
soil_sensor = analogio.AnalogIn(board.A0)
print("Sensor initialized!")

print("\nReading raw ADC values every 2 seconds...")
print("Use these values to calibrate your sensor in config.py")
print("-"*60)
print("Instructions:")
print("1. Hold sensor in DRY AIR - note the 'Raw Value'")
print("2. Put sensor in WATER (up to line) - note the 'Raw Value'")
print("3. Update config.py with these values")
print("-"*60)
print(f"{'Time (s)':<12} {'Raw Value':<15} {'Voltage (V)':<12}")
print("-"*60)

start_time = time.monotonic()
reading_count = 0

try:
    while True:
        # Read raw ADC value (0-65535 for 16-bit)
        raw_value = soil_sensor.value

        # Convert to voltage (0-3.3V)
        voltage = (raw_value / 65535.0) * 3.3

        # Calculate elapsed time
        elapsed = time.monotonic() - start_time

        # Display reading
        print(f"{elapsed:>10.1f}s  {raw_value:<15d} {voltage:<12.2f}V")

        reading_count += 1

        # Wait 2 seconds
        time.sleep(2)

except KeyboardInterrupt:
    print("\n" + "-"*60)
    print(f"Test stopped. Total readings: {reading_count}")
    print("\nNext steps:")
    print("1. Find your DRY value from readings in air")
    print("2. Find your WET value from readings in water")
    print("3. Update config.py:")
    print("   SOIL_DRY_VALUE_CAPACITIVE = <dry_value>")
    print("   SOIL_WET_VALUE_CAPACITIVE = <wet_value>")
    print("="*60)
