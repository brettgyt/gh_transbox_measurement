"""
Test all sensors: HTU21D (temp/humidity) and TSL2561 (light)
"""
import board
import busio
import time
from htu21d import HTU21D
from tsl2561 import TSL2561

print("\n" + "="*60)
print("SENSOR TEST - HTU21D + TSL2561")
print("="*60)

# Initialize I2C
print("\nInitializing I2C bus...")
i2c = busio.I2C(board.SCL, board.SDA)

# Initialize HTU21D (Temperature/Humidity)
print("Initializing HTU21D sensor...")
try:
    htu = HTU21D(i2c)
    print("✓ HTU21D initialized successfully")
except Exception as e:
    print(f"✗ HTU21D initialization failed: {e}")
    htu = None

# Initialize TSL2561 (Light/Lux)
print("Initializing TSL2561 sensor...")
try:
    tsl = TSL2561(i2c)
    print("✓ TSL2561 initialized successfully")
except Exception as e:
    print(f"✗ TSL2561 initialization failed: {e}")
    tsl = None

print("\n" + "="*60)
print("Reading sensors (will take 5 readings, 2 seconds apart)...")
print("="*60)

for i in range(5):
    print(f"\n--- Reading {i+1} of 5 ---")

    # Read HTU21D
    if htu:
        try:
            temp_c = htu.temperature
            temp_f = (temp_c * 9/5) + 32
            humidity = htu.humidity
            print(f"Temperature: {temp_f:.2f}°F ({temp_c:.2f}°C)")
            print(f"Humidity:    {humidity:.2f}%")
        except Exception as e:
            print(f"Error reading HTU21D: {e}")

    # Read TSL2561
    if tsl:
        try:
            lux = tsl.lux
            if lux is not None:
                print(f"Light:       {lux:.2f} lux")
            else:
                print("Light:       No reading (sensor may be saturated or dark)")
        except Exception as e:
            print(f"Error reading TSL2561: {e}")

    if i < 4:  # Don't wait after last reading
        time.sleep(2)

print("\n" + "="*60)
print("Sensor test complete!")
print("="*60)

# Provide interpretation
print("\nExpected ranges:")
print("  Temperature: 60-80°F indoors is typical")
print("  Humidity:    30-60% indoors is typical")
print("  Light:       0-50 lux = dark room")
print("               50-500 lux = indoor lighting")
print("               500+ lux = bright indoor or outdoor shade")
print("               10,000+ lux = full daylight")
print("="*60)
