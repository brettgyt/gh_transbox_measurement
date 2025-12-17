"""
Scan for available WiFi networks
"""
import board
import busio
import digitalio
from digitalio import DigitalInOut
import time
from adafruit_esp32spi import adafruit_esp32spi

print("\n" + "="*60)
print("WiFi Network Scanner")
print("="*60)

# Initialize ESP32
esp32_cs = DigitalInOut(board.ESP_CS)
esp32_ready = DigitalInOut(board.ESP_BUSY)
esp32_reset = DigitalInOut(board.ESP_RESET)

spi = busio.SPI(board.SCK, board.MOSI, board.MISO)
esp = adafruit_esp32spi.ESP_SPIcontrol(spi, esp32_cs, esp32_ready, esp32_reset)

print("\nScanning for WiFi networks...")
print("(This may take 10-15 seconds)")
print("-"*60)

networks = esp.scan_networks()

print("\nFound " + str(len(networks)) + " networks:")
print("-"*60)

for network in networks:
    # Network object has ssid and rssi attributes
    try:
        ssid = network.ssid.decode('utf-8') if isinstance(network.ssid, bytes) else str(network.ssid)
        rssi = network.rssi
    except AttributeError:
        # Fallback to dict access
        ssid = network['ssid'].decode('utf-8') if isinstance(network['ssid'], bytes) else network['ssid']
        rssi = network['rssi']

    # Signal strength indicator
    if rssi > -50:
        signal = "Excellent"
    elif rssi > -60:
        signal = "Good"
    elif rssi > -70:
        signal = "Fair"
    else:
        signal = "Weak"

    print("SSID: " + ssid)
    print("  Signal: " + str(rssi) + " dBm (" + signal + ")")
    print("")

print("="*60)
print("\nLooking for your network: TGCguest")
found = False
for network in networks:
    try:
        ssid = network.ssid.decode('utf-8') if isinstance(network.ssid, bytes) else str(network.ssid)
    except AttributeError:
        ssid = network['ssid'].decode('utf-8') if isinstance(network['ssid'], bytes) else network['ssid']
    if 'TGC' in ssid.upper() or 'GUEST' in ssid.upper():
        print("  Found similar: " + ssid)
        found = True

if not found:
    print("  Not found in scan results")

print("\n" + "="*60)
