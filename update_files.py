#!/usr/bin/env python3
"""
Update files on Metro M4 via REPL
"""
import serial
import time

port = '/dev/ttyACM0'
baudrate = 115200

print("Connecting to Metro M4...")
ser = serial.Serial(port, baudrate, timeout=1)
time.sleep(1)

# Enter REPL
print("Entering REPL...")
ser.write(b'\x03')  # Ctrl-C
time.sleep(0.5)

# Clear buffer
while ser.in_waiting > 0:
    ser.read(ser.in_waiting)
    time.sleep(0.1)

# Read the updated config.py content
print("Reading updated config.py...")
with open('/home/brett/Dropbox/Documents/Engineering/temp_humidity measurement/config.py', 'r') as f:
    config_content = f.read()

# Read the updated code.py content
print("Reading updated code.py...")
with open('/home/brett/Dropbox/Documents/Engineering/temp_humidity measurement/code.py', 'r') as f:
    code_content = f.read()

# Write config.py
print("Writing config.py to board...")
ser.write(b'with open("/config.py", "w") as f:\r')
time.sleep(0.2)
for line in config_content.split('\n'):
    escaped = line.replace('\\', '\\\\').replace('"', '\\"')
    cmd = f'    f.write("{escaped}\\n")\r'.encode('utf-8')
    ser.write(cmd)
    time.sleep(0.05)
ser.write(b'\r')
time.sleep(0.5)

print("Writing code.py to board...")
ser.write(b'with open("/code.py", "w") as f:\r')
time.sleep(0.2)
for line in code_content.split('\n'):
    escaped = line.replace('\\', '\\\\').replace('"', '\\"')
    cmd = f'    f.write("{escaped}\\n")\r'.encode('utf-8')
    ser.write(cmd)
    time.sleep(0.05)
ser.write(b'\r')
time.sleep(0.5)

print("Files updated! Resetting board...")
ser.write(b'import microcontroller\r')
time.sleep(0.2)
ser.write(b'microcontroller.reset()\r')

ser.close()
print("Done!")
