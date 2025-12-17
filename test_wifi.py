"""
Test WiFi connection on Metro M4 AirLift
"""
import board
import busio
import digitalio
from digitalio import DigitalInOut
import time

# Import ESP32 SPI
try:
    from adafruit_esp32spi import adafruit_esp32spi
    import adafruit_esp32spi.adafruit_esp32spi_socket as socket
except ImportError as e:
    print("Failed to import ESP32 SPI libraries: " + str(e))
    print("Make sure adafruit_esp32spi is in the lib folder")
    raise

# Import secrets
try:
    from secrets import secrets
except ImportError:
    print("WiFi secrets not found in secrets.py")
    raise

print("\n" + "="*60)
print("WiFi Connection Test - Metro M4 AirLift")
print("="*60)

# ESP32 SPI pins for Metro M4 AirLift
esp32_cs = DigitalInOut(board.ESP_CS)
esp32_ready = DigitalInOut(board.ESP_BUSY)
esp32_reset = DigitalInOut(board.ESP_RESET)

print("\nInitializing ESP32 SPI...")
spi = busio.SPI(board.SCK, board.MOSI, board.MISO)

try:
    esp = adafruit_esp32spi.ESP_SPIcontrol(spi, esp32_cs, esp32_ready, esp32_reset)
    print("✓ ESP32 initialized")
except Exception as e:
    print("✗ Failed to initialize ESP32: " + str(e))
    raise

# Print ESP32 info
print("\n" + "-"*60)
print("ESP32 Information:")
print("-"*60)
try:
    fw_version = '.'.join(str(i) for i in esp.firmware_version)
    mac_addr = ':'.join('%02X' % i for i in esp.MAC_address)
    print("Firmware version: " + fw_version)
    print("MAC address: " + mac_addr)
except Exception as e:
    print("Could not read ESP32 info: " + str(e))

# Connect to WiFi
print("\n" + "-"*60)
print("Connecting to WiFi...")
print("-"*60)
print("SSID: " + secrets['ssid'])

try:
    esp.connect_AP(secrets['ssid'], secrets['password'])
    print("✓ Connected to WiFi!")
except Exception as e:
    print("✗ Failed to connect: " + str(e))
    print("\nTroubleshooting:")
    print("  - Check that SSID and password are correct in secrets.py")
    print("  - Make sure the network is 2.4GHz (5GHz not supported)")
    print("  - Check that the network is in range")
    raise

# Print connection info
print("\n" + "-"*60)
print("Connection Details:")
print("-"*60)
ip_str = '.'.join(str(i) for i in esp.ip_address)
print("IP Address: " + ip_str)
print("Signal Strength (RSSI): " + str(esp.rssi) + " dBm")

# Test internet connectivity
print("\n" + "-"*60)
print("Testing Internet Connectivity...")
print("-"*60)

try:
    print("Attempting to ping 8.8.8.8 (Google DNS)...")
    result = esp.ping("8.8.8.8")
    if result:
        print("✓ Ping successful! Response time: " + str(result) + " ms")
    else:
        print("✗ Ping failed (no response)")
except Exception as e:
    print("✗ Ping failed: " + str(e))

# Test DNS resolution
try:
    print("\nTesting DNS resolution (io.adafruit.com)...")
    ip = esp.get_host_by_name("io.adafruit.com")
    ip_str = '.'.join(str(i) for i in ip)
    print("✓ DNS working! io.adafruit.com resolves to: " + ip_str)
except Exception as e:
    print("✗ DNS failed: " + str(e))

print("\n" + "="*60)
print("WiFi test complete!")
print("="*60)
