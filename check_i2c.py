#!/usr/bin/env python3
"""
Check I2C devices on Metro M4
"""
import serial
import time

port = '/dev/ttyACM0'
baudrate = 115200

print("Connecting to Metro M4...")
ser = serial.Serial(port, baudrate, timeout=0.5)

# Wait a moment
time.sleep(0.5)

# Send CTRL-C to interrupt any running code
print("Interrupting current code...")
ser.write(b'\x03')
time.sleep(0.3)

# Clear buffer
while ser.in_waiting > 0:
    ser.read(ser.in_waiting)

# Send CTRL-D to reload
print("Reloading code...")
ser.write(b'\x04')

# Read output
print("\n" + "="*60)
print("OUTPUT FROM BOARD:")
print("="*60)

start_time = time.time()
output_lines = []

while (time.time() - start_time) < 30:
    if ser.in_waiting > 0:
        try:
            line = ser.readline().decode('utf-8', errors='ignore').rstrip()
            if line:
                print(line)
                output_lines.append(line)
        except:
            pass
    time.sleep(0.05)

print("="*60)

# Look for device addresses in output
devices_found = []
for line in output_lines:
    if "0x" in line.lower() and "found" in line.lower():
        devices_found.append(line)

if devices_found:
    print(f"\n✓ Found {len(devices_found)} I2C device(s)!")
else:
    print("\n! No I2C devices detected in output")

ser.close()
