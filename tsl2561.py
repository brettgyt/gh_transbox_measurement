"""
TSL2561 Lux Sensor Driver for CircuitPython
Simple driver for reading light levels
"""

import time

class TSL2561:
    """TSL2561 light sensor driver"""

    # I2C addresses
    ADDR_FLOAT = 0x39  # ADDR pin floating (default)
    ADDR_LOW = 0x29    # ADDR pin to GND
    ADDR_HIGH = 0x49   # ADDR pin to VCC

    # Commands
    CMD_BIT = 0x80
    CMD_WORD = 0x20

    # Registers
    REG_CONTROL = 0x00
    REG_TIMING = 0x01
    REG_ID = 0x0A
    REG_DATA0LOW = 0x0C
    REG_DATA1LOW = 0x0E

    # Power control
    POWER_ON = 0x03
    POWER_OFF = 0x00

    # Integration time and gain settings
    INTEGRATION_TIME_13MS = 0x00   # 13.7ms
    INTEGRATION_TIME_101MS = 0x01  # 101ms
    INTEGRATION_TIME_402MS = 0x02  # 402ms
    GAIN_1X = 0x00
    GAIN_16X = 0x10

    def __init__(self, i2c, address=ADDR_FLOAT):
        """Initialize TSL2561

        Args:
            i2c: busio.I2C object
            address: I2C address (default 0x39)
        """
        self.i2c = i2c
        self.address = address

        # Power on the sensor
        self._write_register(self.REG_CONTROL, self.POWER_ON)
        time.sleep(0.5)  # Wait for sensor to power up

        # Set integration time to 402ms with 1x gain (good for most conditions)
        self._write_register(self.REG_TIMING, self.INTEGRATION_TIME_402MS | self.GAIN_1X)

        self._integration_time = 402  # Store integration time in ms
        self._gain = 1  # Store current gain

    def _write_register(self, register, value):
        """Write a byte to a register"""
        buffer = bytearray([self.CMD_BIT | register, value])
        while not self.i2c.try_lock():
            pass
        try:
            self.i2c.writeto(self.address, buffer)
        finally:
            self.i2c.unlock()

    def _read_register(self, register, length=1):
        """Read bytes from a register"""
        buffer = bytearray(length)
        while not self.i2c.try_lock():
            pass
        try:
            self.i2c.writeto(self.address, bytes([self.CMD_BIT | self.CMD_WORD | register]))
            self.i2c.readfrom_into(self.address, buffer)
        finally:
            self.i2c.unlock()
        return buffer

    def read_raw(self):
        """Read raw values from both channels

        Returns:
            tuple: (channel0, channel1) raw values
                   channel0: visible + infrared light
                   channel1: infrared only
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

        # Scale based on integration time and gain
        scale_factor = 1.0
        if self._integration_time == 13.7:
            scale_factor = 322.0 / 11.0
        elif self._integration_time == 101:
            scale_factor = 322.0 / 81.0
        else:  # 402ms
            scale_factor = 322.0 / 322.0

        if self._gain == 16:
            scale_factor = scale_factor / 16.0

        # Scale the raw values
        channel0_scaled = channel0 * scale_factor
        channel1_scaled = channel1 * scale_factor

        # Calculate ratio
        ratio = channel1_scaled / channel0_scaled if channel0_scaled > 0 else 0

        # Calculate lux based on ratio (T, FN, and CL package)
        if ratio <= 0.50:
            lux = 0.0304 * channel0_scaled - 0.062 * channel0_scaled * (ratio ** 1.4)
        elif ratio <= 0.61:
            lux = 0.0224 * channel0_scaled - 0.031 * channel1_scaled
        elif ratio <= 0.80:
            lux = 0.0128 * channel0_scaled - 0.0153 * channel1_scaled
        elif ratio <= 1.30:
            lux = 0.00146 * channel0_scaled - 0.00112 * channel1_scaled
        else:
            lux = 0.0

        return max(0.0, lux)

    @property
    def lux(self):
        """Read and calculate lux value"""
        channel0, channel1 = self.read_raw()
        return self.calculate_lux(channel0, channel1)

    @property
    def visible(self):
        """Read visible light (channel0 - channel1)"""
        channel0, channel1 = self.read_raw()
        return max(0, channel0 - channel1)

    @property
    def infrared(self):
        """Read infrared light (channel1)"""
        _, channel1 = self.read_raw()
        return channel1
