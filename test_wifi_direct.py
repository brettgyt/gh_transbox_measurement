"""
Direct WiFi connection test with explicit SSID
"""
import board
import busio
import digitalio
from digitalio import DigitalInOut
import time
from adafruit_esp32spi import adafruit_esp32spi

print("\n" + "="*60)
print("Direct WiFi Connection Test")
print("="*60)

# Initialize ESP32
esp32_cs = DigitalInOut(board.ESP_CS)
esp32_ready = DigitalInOut(board.ESP_BUSY)
esp32_reset = DigitalInOut(board.ESP_RESET)

spi = busio.SPI(board.SCK, board.MOSI, board.MISO)
esp = adafruit_esp32spi.ESP_SPIcontrol(spi, esp32_cs, esp32_ready, esp32_reset)

print("ESP32 initialized")

# Scan first to populate the network list
print("\nScanning for networks first...")
networks = esp.scan_networks()
print("Found " + str(len(networks)) + " networks")

# Find our network
target_found = False
for network in networks:
    ssid = network.ssid.decode('utf-8') if isinstance(network.ssid, bytes) else str(network.ssid)
    if ssid == "TGCguest":
        target_found = True
        print("✓ Found TGCguest in scan results (RSSI: " + str(network.rssi) + " dBm)")
        break

if not target_found:
    print("✗ TGCguest not found in scan!")

# Try connecting with the exact SSID bytes as seen in scan
print("\nAttempting to connect to: TGCguest")
print("Password: TGCguest20")
print("-"*60)

try:
    # Use byte strings to avoid any encoding issues
    ssid_bytes = b'TGCguest'
    password_bytes = b'TGCguest20'

    esp.connect_AP(ssid_bytes, password_bytes)
    print("✓ Connected!")

    ip_str = '.'.join(str(i) for i in esp.ip_address)
    print("IP Address: " + ip_str)
    print("RSSI: " + str(esp.rssi) + " dBm")

    # Test ping
    print("\nTesting internet...")
    result = esp.ping("8.8.8.8")
    if result:
        print("✓ Ping successful: " + str(result) + " ms")

    # Test DNS
    print("\nTesting DNS...")
    ip = esp.get_host_by_name("io.adafruit.com")
    print("✓ Adafruit IO reachable!")

    print("\n" + "="*60)
    print("SUCCESS! Device can connect to internet")
    print("="*60)

except Exception as e:
    print("✗ Connection failed: " + str(e))
    print("\nDebug info:")
    print("  Error type: " + str(type(e)))
    print("  Error message: " + str(e))
