#!/usr/bin/env python3
"""
Read serial output from CircuitPython board
"""
import serial
import time
import sys

port = '/dev/ttyACM0'
baudrate = 115200

try:
    ser = serial.Serial(port, baudrate, timeout=0.1)
    print(f"Connected to {port}")

    # Clear any existing data
    ser.reset_input_buffer()
    time.sleep(0.2)

    # Send CTRL-D to reload
    print("Sending CTRL-D to reload...")
    ser.write(b'\x04')
    time.sleep(1)

    # Read output for 15 seconds
    print("Reading output...")
    start_time = time.time()
    data_received = False

    while (time.time() - start_time) < 15:
        if ser.in_waiting > 0:
            data_received = True
            line = ser.readline().decode('utf-8', errors='ignore')
            print(line, end='')
        else:
            time.sleep(0.1)

    if not data_received:
        print("\nNo data received. Board may be waiting in REPL or code may have errors.")

    ser.close()

except serial.SerialException as e:
    print(f"Error: {e}")
    sys.exit(1)
