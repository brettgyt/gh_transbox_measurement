"""
Simple HTU21D Temperature and Humidity Sensor Driver
For CircuitPython on Metro M4 AirLift
"""

import time

class HTU21D:
    """HTU21D temperature and humidity sensor driver"""

    # I2C address
    ADDRESS = 0x40

    # Commands
    CMD_TEMP = 0xE3  # Trigger temperature measurement
    CMD_HUMIDITY = 0xE5  # Trigger humidity measurement

    def __init__(self, i2c):
        """Initialize the HTU21D sensor

        Args:
            i2c: busio.I2C object
        """
        self.i2c = i2c
        self._buffer = bytearray(3)

    @property
    def temperature(self):
        """Read temperature in Celsius"""
        while not self.i2c.try_lock():
            pass
        try:
            # Send temperature measurement command
            self.i2c.writeto(self.ADDRESS, bytes([self.CMD_TEMP]))
            time.sleep(0.05)  # Wait for measurement

            # Read 3 bytes (MSB, LSB, CRC)
            self.i2c.readfrom_into(self.ADDRESS, self._buffer)

            # Calculate temperature
            temp_raw = (self._buffer[0] << 8) | self._buffer[1]
            temp_c = -46.85 + (175.72 * temp_raw / 65536.0)

            return temp_c
        finally:
            self.i2c.unlock()

    @property
    def relative_humidity(self):
        """Read relative humidity in percent"""
        while not self.i2c.try_lock():
            pass
        try:
            # Send humidity measurement command
            self.i2c.writeto(self.ADDRESS, bytes([self.CMD_HUMIDITY]))
            time.sleep(0.02)  # Wait for measurement

            # Read 3 bytes (MSB, LSB, CRC)
            self.i2c.readfrom_into(self.ADDRESS, self._buffer)

            # Calculate humidity
            hum_raw = (self._buffer[0] << 8) | self._buffer[1]
            hum_pct = -6 + (125.0 * hum_raw / 65536.0)

            # Clamp to 0-100%
            return max(0, min(100, hum_pct))
        finally:
            self.i2c.unlock()

    @property
    def humidity(self):
        """Alias for relative_humidity"""
        return self.relative_humidity
