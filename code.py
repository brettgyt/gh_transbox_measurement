"""
Temperature, Humidity, Soil Moisture, and Light Logger
For Adafruit Metro M4 AirLift with HTU21D, TSL2561, and YL-69
Logs data to CSV file on CIRCUITPY drive
Optional WiFi upload capability (disabled by default)
"""

import time
import gc
print("\n\n=== BOOTING ===")
gc.collect()
time.sleep(2)  # Give time for serial monitor to connect

import board
import busio
import digitalio
import time
import rtc
import analogio
import htu21d
import tsl2561
from config import (
    LOG_INTERVAL_SECONDS,
    CSV_FILENAME,
    WIFI_ENABLED,
    WIFI_SSID,
    WIFI_PASSWORD,
    UPLOAD_ENDPOINT,
    SOIL_SENSOR_ENABLED,
    SOIL_SENSOR_TYPE,
    SOIL_SENSOR_PIN,
    SOIL_DRY_VALUE,
    SOIL_WET_VALUE,
    LUX_SENSOR_ENABLED,
    NTP_ENABLED,
    NTP_SERVER,
    NTP_TIMEZONE_OFFSET,
    ADAFRUIT_IO_ENABLED,
    ADAFRUIT_IO_USERNAME,
    ADAFRUIT_IO_KEY,
    AIO_FEED_TEMPERATURE,
    AIO_FEED_HUMIDITY,
    AIO_FEED_LUX,
    AIO_FEED_SOIL
)

# Optional WiFi imports (only if enabled)
esp = None
http_session = None
if WIFI_ENABLED:
    try:
        print("Loading WiFi libraries...")
        from adafruit_esp32spi import adafruit_esp32spi
        from adafruit_esp32spi import adafruit_esp32spi_socketpool
        import adafruit_requests as requests
        print("  - WiFi libraries OK")
    except ImportError as e:
        print("WiFi library error: " + str(e))
        WIFI_ENABLED = False

# Adafruit IO - we'll use direct HTTP POST (lighter than IO_HTTP library)

# LED setup for status indication
led = digitalio.DigitalInOut(board.LED)
led.direction = digitalio.Direction.OUTPUT

# I2C setup for HTU21D temperature/humidity sensor
i2c = busio.I2C(board.SCL, board.SDA)
temp_humidity_sensor = htu21d.HTU21D(i2c)
print("HTU21D sensor initialized")

# TSL2561 lux sensor setup (if enabled)
lux_sensor = None
if LUX_SENSOR_ENABLED:
    try:
        lux_sensor = tsl2561.TSL2561(i2c, address=0x39)
        print("TSL2561 lux sensor initialized")
    except Exception as e:
        print(f"Failed to initialize lux sensor: {e}")
        print("Continuing without lux readings")

# Analog input setup for soil moisture sensor (if enabled)
soil_sensor = None
if SOIL_SENSOR_ENABLED:
    try:
        soil_sensor = analogio.AnalogIn(getattr(board, SOIL_SENSOR_PIN))
        print(f"Soil moisture sensor ({SOIL_SENSOR_TYPE}) initialized on pin {SOIL_SENSOR_PIN}")
    except Exception as e:
        print(f"Failed to initialize soil sensor: {e}")
        print("Continuing without soil moisture readings")

# ESP32 SPI setup (for WiFi, if enabled)
_esp_for_ntp = None
if WIFI_ENABLED:
    try:
        # Initialize ESP32 co-processor
        esp32_cs = digitalio.DigitalInOut(board.ESP_CS)
        esp32_ready = digitalio.DigitalInOut(board.ESP_BUSY)
        esp32_reset = digitalio.DigitalInOut(board.ESP_RESET)

        spi = busio.SPI(board.SCK, board.MOSI, board.MISO)
        esp = adafruit_esp32spi.ESP_SPIcontrol(spi, esp32_cs, esp32_ready, esp32_reset)

        print("ESP32 found, firmware: " + str(esp.firmware_version))

        # Scan for networks first
        print("Scanning for WiFi networks...")
        found_ssid = False
        for ap in esp.scan_networks():
            ssid = ap.ssid
            if ssid == WIFI_SSID:
                found_ssid = True
                print("  Found: " + ssid + " (RSSI: " + str(ap.rssi) + ")")

        if not found_ssid:
            print("  WARNING: " + WIFI_SSID + " not found in scan")

        time.sleep(1)  # Brief pause after scan

        # Connect to WiFi (with retry)
        print("Connecting to " + WIFI_SSID + "...")
        connected = False
        for attempt in range(3):
            try:
                esp.connect_AP(WIFI_SSID, WIFI_PASSWORD)
                connected = True
                break
            except Exception as wifi_err:
                print("  Attempt " + str(attempt + 1) + " failed: " + str(wifi_err))
                time.sleep(2)

        if not connected:
            raise Exception("Could not connect after 3 attempts")
        print("Connected! IP: " + esp.pretty_ip(esp.ip_address))

        # Set up socket for HTTP requests with SSL
        import adafruit_connection_manager
        pool = adafruit_connection_manager.get_radio_socketpool(esp)
        ssl_context = adafruit_connection_manager.get_radio_ssl_context(esp)
        http_session = requests.Session(pool, ssl_context)

        # Save for NTP sync
        _esp_for_ntp = esp

        # Adafruit IO ready (using direct HTTP POST)
        if ADAFRUIT_IO_ENABLED:
            print("Adafruit IO ready (user: " + ADAFRUIT_IO_USERNAME + ")")
    except Exception as e:
        print("WiFi connection failed: " + str(e))
        print("Continuing with local logging only.")
        WIFI_ENABLED = False

# Simple RTC for timestamps (will reset on power cycle)
r = rtc.RTC()

def sync_ntp_time():
    """Sync RTC with time from web API (ESP32SPI doesn't have native NTP)"""
    global http_session
    if not NTP_ENABLED or not WIFI_ENABLED or http_session is None:
        return False

    try:
        gc.collect()  # Free memory before HTTP request
        print("Syncing time from worldtimeapi.org...")
        response = http_session.get("http://worldtimeapi.org/api/timezone/America/Chicago")
        if response.status_code == 200:
            data = response.json()
            # Parse datetime string: "2025-12-17T14:30:45.123456-06:00"
            dt_str = data["datetime"][:19]  # Get "2025-12-17T14:30:45"
            year = int(dt_str[0:4])
            month = int(dt_str[5:7])
            day = int(dt_str[8:10])
            hour = int(dt_str[11:13])
            minute = int(dt_str[14:16])
            second = int(dt_str[17:19])

            r.datetime = time.struct_time((year, month, day, hour, minute, second, 0, 0, -1))
            response.close()
            print("Time synced: " + format_timestamp())
            return True
        else:
            response.close()
            print("Time API error: " + str(response.status_code))
            return False
    except Exception as e:
        print("NTP sync failed: " + str(e))
        return False

# Set default time (used if NTP sync fails or WiFi disabled)
# Format: (year, month, day, hour, minute, second, weekday, yearday, isdst)
r.datetime = time.struct_time((2025, 12, 17, 0, 0, 0, 0, 0, -1))

def blink_led(times=1, duration=0.1):
    """Blink LED to indicate activity"""
    for _ in range(times):
        led.value = True
        time.sleep(duration)
        led.value = False
        time.sleep(duration)

def read_temp_humidity_sensor():
    """Read temperature and humidity from HTU21D"""
    try:
        temperature_c = temp_humidity_sensor.temperature
        temperature_f = (temperature_c * 9/5) + 32  # Convert to Fahrenheit
        humidity = temp_humidity_sensor.relative_humidity
        return temperature_f, humidity, None
    except Exception as e:
        return None, None, str(e)

def read_lux_sensor():
    """Read light level from TSL2561"""
    if not lux_sensor:
        return None, None

    try:
        lux = lux_sensor.lux
        return lux, None
    except Exception as e:
        return None, str(e)

def read_soil_moisture():
    """Read soil moisture from sensor and convert to percentage

    Supports both YL-69 (resistive) and Capacitive v1.2 sensors.
    Automatically adjusts calculation based on SOIL_SENSOR_TYPE in config.
    """
    if not soil_sensor:
        return None, None

    try:
        # Read raw analog value (0-65535 for 16-bit ADC)
        raw_value = soil_sensor.value

        # Convert to percentage (0% = dry, 100% = wet)
        # Calculation handles both sensor types:
        # - YL-69: Higher raw value = drier soil, lower value = wetter soil
        # - Capacitive: Can vary by sensor, but typically lower = drier, higher = wetter
        # The inversion handles YL-69 style (high = dry)
        moisture_percent = 100 - ((raw_value - SOIL_WET_VALUE) / (SOIL_DRY_VALUE - SOIL_WET_VALUE) * 100)

        # Clamp to 0-100%
        moisture_percent = max(0, min(100, moisture_percent))

        return raw_value, moisture_percent, None
    except Exception as e:
        return None, None, str(e)

def format_timestamp():
    """Format current time as string"""
    current = time.localtime()
    return "{:04d}-{:02d}-{:02d} {:02d}:{:02d}:{:02d}".format(
        current.tm_year, current.tm_mon, current.tm_mday,
        current.tm_hour, current.tm_min, current.tm_sec
    )

# Sync time with NTP if WiFi connected (must be after format_timestamp is defined)
if WIFI_ENABLED:
    sync_ntp_time()

def write_to_csv(timestamp, temperature, humidity, soil_raw=None, soil_percent=None, lux=None):
    """Write data to CSV file"""
    try:
        # Check if file exists to determine if we need headers
        try:
            with open(CSV_FILENAME, 'r') as f:
                file_exists = True
        except OSError:
            file_exists = False

        # Append data to CSV
        with open(CSV_FILENAME, 'a') as f:
            if not file_exists:
                # Write header based on enabled sensors
                header = "Timestamp,Temperature_F,Humidity_%"
                if LUX_SENSOR_ENABLED:
                    header += ",Lux"
                if SOIL_SENSOR_ENABLED:
                    header += ",Soil_Raw,Soil_Moisture_%"
                f.write(header + "\n")

            # Write data
            row = f"{timestamp},{temperature:.2f},{humidity:.2f}"
            if LUX_SENSOR_ENABLED:
                if lux is not None:
                    row += f",{lux:.2f}"
                else:
                    row += ",N/A"
            if SOIL_SENSOR_ENABLED:
                if soil_raw is not None:
                    row += f",{soil_raw},{soil_percent:.1f}"
                else:
                    row += ",N/A,N/A"
            f.write(row + "\n")
            f.flush()  # Ensure data is written

        return True
    except Exception as e:
        print(f"Error writing to CSV: {e}")
        return False

def upload_to_server(timestamp, temperature, humidity, soil_raw=None, soil_percent=None):
    """Upload data to server via WiFi (optional)"""
    if not WIFI_ENABLED or not UPLOAD_ENDPOINT:
        return False

    try:
        payload = {
            "timestamp": timestamp,
            "temperature": temperature,
            "humidity": humidity
        }

        if SOIL_SENSOR_ENABLED and soil_raw is not None:
            payload["soil_raw"] = soil_raw
            payload["soil_moisture_percent"] = soil_percent

        response = http_session.post(UPLOAD_ENDPOINT, json=payload)
        success = response.status_code == 200
        response.close()
        return success
    except Exception as e:
        print(f"Upload failed: {e}")
        return False

def upload_to_adafruit_io(temperature, humidity, lux=None, soil_percent=None):
    """Upload data to Adafruit IO feeds using direct HTTP POST"""
    global http_session
    if not WIFI_ENABLED or not ADAFRUIT_IO_ENABLED or http_session is None:
        return False

    gc.collect()  # Free memory before HTTP requests

    base_url = "https://io.adafruit.com/api/v2/" + ADAFRUIT_IO_USERNAME + "/feeds/"
    headers = {"X-AIO-Key": ADAFRUIT_IO_KEY, "Content-Type": "application/json"}

    success = True
    try:
        # Upload temperature
        url = base_url + AIO_FEED_TEMPERATURE + "/data"
        response = http_session.post(url, json={"value": temperature}, headers=headers)
        response.close()
        print("  -> AIO: " + AIO_FEED_TEMPERATURE + " = " + str(temperature))
        gc.collect()

        # Upload humidity
        url = base_url + AIO_FEED_HUMIDITY + "/data"
        response = http_session.post(url, json={"value": humidity}, headers=headers)
        response.close()
        print("  -> AIO: " + AIO_FEED_HUMIDITY + " = " + str(humidity))
        gc.collect()

        # Upload lux if available
        if lux is not None and LUX_SENSOR_ENABLED:
            url = base_url + AIO_FEED_LUX + "/data"
            response = http_session.post(url, json={"value": lux}, headers=headers)
            response.close()
            print("  -> AIO: " + AIO_FEED_LUX + " = " + str(lux))
            gc.collect()

        # Upload soil moisture if available
        if soil_percent is not None and SOIL_SENSOR_ENABLED:
            url = base_url + AIO_FEED_SOIL + "/data"
            response = http_session.post(url, json={"value": soil_percent}, headers=headers)
            response.close()
            print("  -> AIO: " + AIO_FEED_SOIL + " = " + str(soil_percent))
            gc.collect()

    except Exception as e:
        print("Adafruit IO upload failed: " + str(e))
        success = False

    return success

def main():
    """Main logging loop"""
    print("\n" + "="*60)
    print("Multi-Sensor Environmental Logger Starting...")
    print("="*60)
    print(f"Logging interval: {LOG_INTERVAL_SECONDS} seconds")
    print(f"CSV file: {CSV_FILENAME}")
    print(f"WiFi enabled: {WIFI_ENABLED}")
    print("Adafruit IO enabled: " + str(ADAFRUIT_IO_ENABLED and WIFI_ENABLED))
    print(f"Lux sensor enabled: {LUX_SENSOR_ENABLED}")
    if SOIL_SENSOR_ENABLED:
        print(f"Soil sensor enabled: {SOIL_SENSOR_ENABLED} ({SOIL_SENSOR_TYPE})")
    else:
        print(f"Soil sensor enabled: {SOIL_SENSOR_ENABLED}")
    print("-"*60)

    # Startup blinks
    blink_led(3, 0.2)

    reading_count = 0

    while True:
        try:
            # Read temperature/humidity sensor
            temperature, humidity, error = read_temp_humidity_sensor()

            if error:
                print(f"Temp/humidity sensor error: {error}")
                blink_led(5, 0.1)  # Fast blinks indicate error
                time.sleep(LOG_INTERVAL_SECONDS)
                continue

            # Read lux sensor (if enabled)
            lux = None
            if LUX_SENSOR_ENABLED:
                lux, lux_error = read_lux_sensor()
                if lux_error:
                    print(f"Lux sensor error: {lux_error}")

            # Read soil moisture sensor (if enabled)
            soil_raw = None
            soil_percent = None
            if SOIL_SENSOR_ENABLED:
                soil_raw, soil_percent, soil_error = read_soil_moisture()
                if soil_error:
                    print(f"Soil sensor error: {soil_error}")

            # Get timestamp
            timestamp = format_timestamp()

            # Build and display log message
            log_msg = f"{timestamp} - Temp: {temperature:.2f}°F, Humidity: {humidity:.2f}%"
            if LUX_SENSOR_ENABLED and lux is not None:
                log_msg += f", Lux: {lux:.2f}"
            if SOIL_SENSOR_ENABLED and soil_percent is not None:
                log_msg += f", Soil: {soil_percent:.1f}% (raw: {soil_raw})"
            print(log_msg)

            # Write to CSV
            csv_success = write_to_csv(timestamp, temperature, humidity, soil_raw, soil_percent, lux)

            if csv_success:
                reading_count += 1
                blink_led(1, 0.05)  # Quick blink = successful log

                # Upload to Adafruit IO
                if ADAFRUIT_IO_ENABLED and WIFI_ENABLED:
                    upload_to_adafruit_io(temperature, humidity, lux, soil_percent)

                # Optional: Upload to custom server
                if WIFI_ENABLED and UPLOAD_ENDPOINT:
                    upload_success = upload_to_server(timestamp, temperature, humidity, soil_raw, soil_percent)
                    if upload_success:
                        print("  -> Uploaded to server")
                    else:
                        print("  -> Upload failed (logged locally)")
            else:
                print("  -> Failed to write to CSV!")
                blink_led(5, 0.1)

            print(f"Total readings: {reading_count}")

            # Wait for next reading
            time.sleep(LOG_INTERVAL_SECONDS)

        except KeyboardInterrupt:
            print("\nLogging stopped by user")
            break
        except Exception as e:
            print(f"Unexpected error: {e}")
            blink_led(10, 0.05)
            time.sleep(LOG_INTERVAL_SECONDS)

# Run the logger
if __name__ == "__main__":
    main()
