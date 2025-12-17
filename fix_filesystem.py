#!/usr/bin/env python3
"""
Connect to REPL and delete problematic files
"""
import serial
import time

port = '/dev/ttyACM0'
baudrate = 115200

print("Connecting to Metro M4 REPL...")
ser = serial.Serial(port, baudrate, timeout=1)
time.sleep(0.5)

# Send Ctrl-C to enter REPL
print("Entering REPL...")
ser.write(b'\x03')
time.sleep(0.5)

# Clear any output
while ser.in_waiting > 0:
    ser.read(ser.in_waiting)
    time.sleep(0.1)

# Send commands to delete files
commands = [
    b'import os\r',
    b'os.remove("/boot.py")\r',
    b'os.remove("/code.py")\r',
    b'print("Files deleted!")\r',
]

print("\nDeleting problematic files...")
for cmd in commands:
    ser.write(cmd)
    time.sleep(0.5)
    if ser.in_waiting > 0:
        output = ser.read(ser.in_waiting).decode('utf-8', errors='ignore')
        print(output, end='')

print("\n\nResetting board...")
ser.write(b'import microcontroller\r')
time.sleep(0.2)
ser.write(b'microcontroller.reset()\r')
time.sleep(0.5)

ser.close()
print("Done! Board should now boot normally without boot.py")
