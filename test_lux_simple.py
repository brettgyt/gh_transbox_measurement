"""
Simple TSL2561 Lux Sensor Test
Reads and displays light levels every 10 seconds
"""

import board
import busio
import time
import tsl2561

print("\n" + "="*60)
print("TSL2561 Light Sensor - 10 Second Reading Test")
print("="*60)

# Initialize I2C
print("\nInitializing I2C bus...")
i2c = busio.I2C(board.SCL, board.SDA)

# Initialize TSL2561 sensor
print("Initializing TSL2561 sensor at address 0x39...")
sensor = tsl2561.TSL2561(i2c, address=0x39)
print("Sensor initialized successfully!")

print("\nReading light levels every 10 seconds...")
print("Press Ctrl+C to stop")
print("-"*60)
print(f"{'Time (s)':<12} {'Lux':<15} {'Visible':<15} {'Infrared':<12}")
print("-"*60)

start_time = time.monotonic()
reading_count = 0

try:
    while True:
        # Read sensor values
        lux = sensor.lux
        visible = sensor.visible
        infrared = sensor.infrared

        # Calculate elapsed time
        elapsed = time.monotonic() - start_time

        # Display reading
        print(f"{elapsed:>10.1f}s  {lux:<15.2f} {visible:<15d} {infrared:<12d}")

        reading_count += 1

        # Wait 10 seconds
        time.sleep(10)

except KeyboardInterrupt:
    print("\n" + "-"*60)
    print(f"Test stopped. Total readings: {reading_count}")
    print("="*60)
