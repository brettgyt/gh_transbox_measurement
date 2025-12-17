"""
Simple I2C scanner to detect connected devices
This will show all I2C devices on the bus
"""

import board
import busio
import time

print("\n" + "="*50)
print("I2C Device Scanner")
print("="*50)

# Initialize I2C
print("\nInitializing I2C bus...")
i2c = busio.I2C(board.SCL, board.SDA)

while not i2c.try_lock():
    pass

print("I2C bus locked and ready!")
print("\nScanning I2C bus for devices...")
print("-"*50)

devices_found = []

for address in range(0x00, 0x80):
    try:
        i2c.writeto(address, b'')
        devices_found.append(address)
        print(f"Device found at address: 0x{address:02X}")
    except Exception:
        pass

i2c.unlock()

print("-"*50)
print(f"\nTotal devices found: {len(devices_found)}")

if len(devices_found) == 0:
    print("\nNo I2C devices detected!")
    print("Check your wiring:")
    print("  - VCC to 3.3V")
    print("  - GND to GND")
    print("  - SDA to SDA")
    print("  - SCL to SCL")
else:
    print("\nDevice addresses found:")
    for addr in devices_found:
        device_name = "Unknown"
        if addr == 0x40:
            device_name = "HTU21D (Temperature/Humidity)"
        elif addr == 0x39:
            device_name = "TSL2561 (Lux sensor) - ADDR floating"
        elif addr == 0x29:
            device_name = "TSL2561 (Lux sensor) - ADDR to GND"
        elif addr == 0x49:
            device_name = "TSL2561 (Lux sensor) - ADDR to VCC"

        print(f"  0x{addr:02X} - {device_name}")

print("\n" + "="*50)
print("Scan complete!")
