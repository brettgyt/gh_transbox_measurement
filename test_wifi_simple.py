"""
Simple WiFi connection test
Tests if we can at least initialize and see the ESP32
"""
import board
import busio
import digitalio
from digitalio import DigitalInOut
import time

print("\n" + "="*60)
print("Simple WiFi Test - Metro M4 AirLift")
print("="*60)

# Import secrets
try:
    from secrets import secrets
    print("✓ Secrets loaded")
    print("  SSID: " + secrets['ssid'])
except ImportError:
    print("✗ Could not load secrets.py")
    raise

# Try to import ESP32 library
print("\nAttempting to import ESP32 library...")
try:
    from adafruit_esp32spi import adafruit_esp32spi
    print("✓ ESP32 library imported successfully")
except ValueError as e:
    print("✗ Library version incompatible: " + str(e))
    print("\nThe .mpy files in lib/adafruit_esp32spi/ are incompatible")
    print("with CircuitPython 9.2.1")
    print("\nYou need to:")
    print("1. Download the latest CircuitPython library bundle from:")
    print("   https://circuitpython.org/libraries")
    print("2. Look for version 9.x bundle (matching your CircuitPython 9.2.1)")
    print("3. Extract and copy the adafruit_esp32spi folder to lib/")
    print("4. Replace the old files")
    raise
except ImportError as e:
    print("✗ Could not import: " + str(e))
    raise

# Initialize ESP32 pins
print("\nInitializing ESP32 SPI pins...")
esp32_cs = DigitalInOut(board.ESP_CS)
esp32_ready = DigitalInOut(board.ESP_BUSY)
esp32_reset = DigitalInOut(board.ESP_RESET)
print("✓ Pins configured")

# Initialize SPI
print("\nInitializing SPI bus...")
spi = busio.SPI(board.SCK, board.MOSI, board.MISO)
print("✓ SPI initialized")

# Initialize ESP32
print("\nInitializing ESP32...")
try:
    esp = adafruit_esp32spi.ESP_SPIcontrol(spi, esp32_cs, esp32_ready, esp32_reset)
    print("✓ ESP32 initialized successfully!")
except Exception as e:
    print("✗ Failed: " + str(e))
    raise

# Get ESP32 info
print("\n" + "-"*60)
print("ESP32 Information:")
print("-"*60)
try:
    fw_version = '.'.join(str(i) for i in esp.firmware_version)
    print("Firmware version: " + fw_version)

    mac_addr = ':'.join('%02X' % i for i in esp.MAC_address)
    print("MAC address: " + mac_addr)
except Exception as e:
    print("Could not read some ESP32 info: " + str(e))

# Connect to WiFi
print("\n" + "-"*60)
print("Connecting to WiFi...")
print("-"*60)

# Try up to 3 times
connected = False
for attempt in range(3):
    try:
        print("Attempt " + str(attempt + 1) + " of 3...")
        esp.connect_AP(secrets['ssid'], secrets['password'])
        print("✓ Connected!")
        connected = True

        ip_str = '.'.join(str(i) for i in esp.ip_address)
        print("IP Address: " + ip_str)
        print("RSSI: " + str(esp.rssi) + " dBm")
        break
    except Exception as e:
        print("✗ Attempt failed: " + str(e))
        if attempt < 2:
            print("Waiting 2 seconds before retry...")
            time.sleep(2)
        else:
            print("\nFailed after 3 attempts")
            raise

# Test ping
if connected:
    print("\n" + "-"*60)
    print("Testing Internet Connectivity...")
    print("-"*60)
    try:
        result = esp.ping("8.8.8.8")
        if result:
            print("✓ Ping 8.8.8.8: " + str(result) + " ms")
        else:
            print("✗ Ping failed")
    except Exception as e:
        print("Ping error: " + str(e))

    # Test DNS
    try:
        print("\nTesting DNS (io.adafruit.com)...")
        ip = esp.get_host_by_name("io.adafruit.com")
        ip_str = '.'.join(str(i) for i in ip)
        print("✓ DNS works! Resolved to: " + ip_str)
    except Exception as e:
        print("✗ DNS failed: " + str(e))

print("\n" + "="*60)
print("WiFi test complete!")
print("="*60)
