"""
Quick test script for TSL2561 Lux Sensor
Copy this to CIRCUITPY drive as code.py to test the sensor
"""

import board
import busio
import time

# Simple TSL2561 driver for testing
class TSL2561:
    """Basic TSL2561 driver for testing"""

    # I2C addresses (default is 0x39 if ADDR pin is floating)
    ADDR_FLOAT = 0x39  # ADDR pin floating
    ADDR_LOW = 0x29    # ADDR pin to GND
    ADDR_HIGH = 0x49   # ADDR pin to VCC

    # Commands
    CMD_BIT = 0x80
    CMD_WORD = 0x20

    # Registers
    REG_CONTROL = 0x00
    REG_TIMING = 0x01
    REG_DATA0LOW = 0x0C
    REG_DATA1LOW = 0x0E

    # Power control
    POWER_ON = 0x03
    POWER_OFF = 0x00

    def __init__(self, i2c, address=ADDR_FLOAT):
        """Initialize TSL2561

        Args:
            i2c: busio.I2C object
            address: I2C address (default 0x39)
        """
        self.i2c = i2c
        self.address = address

        # Lock the I2C bus
        while not self.i2c.try_lock():
            pass

        # Power on the sensor
        self._write_register(self.REG_CONTROL, self.POWER_ON)
        time.sleep(0.5)  # Wait for sensor to power up

        # Set integration time (default: 402ms, high gain)
        self._write_register(self.REG_TIMING, 0x12)

    def _write_register(self, register, value):
        """Write a byte to a register"""
        buffer = bytearray([self.CMD_BIT | register, value])
        self.i2c.writeto(self.address, buffer)

    def _read_register(self, register, length=1):
        """Read bytes from a register"""
        buffer = bytearray(length)
        self.i2c.writeto(self.address, bytes([self.CMD_BIT | self.CMD_WORD | register]))
        self.i2c.readfrom_into(self.address, buffer)
        return buffer

    def read_raw(self):
        """Read raw values from both channels

        Returns:
            tuple: (channel0, channel1) raw values
        """
        # Read channel 0 (visible + infrared)
        data = self._read_register(self.REG_DATA0LOW, 2)
        channel0 = data[0] | (data[1] << 8)

        # Read channel 1 (infrared only)
        data = self._read_register(self.REG_DATA1LOW, 2)
        channel1 = data[0] | (data[1] << 8)

        return (channel0, channel1)

    def calculate_lux(self, channel0, channel1):
        """Calculate lux from raw sensor values

        Args:
            channel0: Visible + IR value
            channel1: IR only value

        Returns:
            float: Lux value
        """
        # Avoid division by zero
        if channel0 == 0:
            return 0.0

        # Calculate ratio
        ratio = channel1 / channel0

        # Calculate lux based on ratio (simplified calculation)
        if ratio <= 0.50:
            lux = 0.0304 * channel0 - 0.062 * channel0 * (ratio ** 1.4)
        elif ratio <= 0.61:
            lux = 0.0224 * channel0 - 0.031 * channel1
        elif ratio <= 0.80:
            lux = 0.0128 * channel0 - 0.0153 * channel1
        elif ratio <= 1.30:
            lux = 0.00146 * channel0 - 0.00112 * channel1
        else:
            lux = 0.0

        return max(0.0, lux)

    @property
    def lux(self):
        """Read and calculate lux value"""
        channel0, channel1 = self.read_raw()
        return self.calculate_lux(channel0, channel1)


def main():
    """Test the TSL2561 sensor"""
    print("\n" + "="*50)
    print("TSL2561 Lux Sensor Test")
    print("="*50)

    # Initialize I2C
    print("\nInitializing I2C bus...")
    i2c = busio.I2C(board.SCL, board.SDA)
    print("I2C bus initialized!")

    # Try to find the sensor at different addresses
    addresses_to_try = [
        (0x39, "ADDR floating"),
        (0x29, "ADDR to GND"),
        (0x49, "ADDR to VCC")
    ]

    sensor = None
    found_address = None

    for addr, description in addresses_to_try:
        try:
            print(f"\nTrying address 0x{addr:02X} ({description})...")
            sensor = TSL2561(i2c, address=addr)
            found_address = addr
            print(f"✓ TSL2561 found at 0x{addr:02X}!")
            break
        except Exception as e:
            print(f"✗ Not found at 0x{addr:02X}")
            continue

    if sensor is None:
        print("\n" + "!"*50)
        print("ERROR: TSL2561 sensor not found!")
        print("Check your wiring:")
        print("  VCC → 3.3V")
        print("  GND → GND")
        print("  SDA → SDA")
        print("  SCL → SCL")
        print("!"*50)
        return

    # Read sensor continuously
    print(f"\nSensor found at address 0x{found_address:02X}")
    print("\nReading light levels (Ctrl+C to stop)...")
    print("-"*50)
    print(f"{'Time':<12} {'CH0 (Vis+IR)':<15} {'CH1 (IR)':<12} {'Lux':<10}")
    print("-"*50)

    reading_count = 0

    try:
        while True:
            # Read raw channels
            channel0, channel1 = sensor.read_raw()

            # Calculate lux
            lux = sensor.calculate_lux(channel0, channel1)

            # Display readings
            timestamp = time.monotonic()
            print(f"{timestamp:>10.1f}s  {channel0:<15d} {channel1:<12d} {lux:<10.1f}")

            reading_count += 1

            # Wait before next reading
            time.sleep(1)

    except KeyboardInterrupt:
        print("\n" + "-"*50)
        print(f"Test completed. Total readings: {reading_count}")
        print("="*50)


if __name__ == "__main__":
    main()
