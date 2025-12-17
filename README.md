# Temperature, Humidity & Soil Moisture Logger

CircuitPython-based data logger for Adafruit Metro M4 Express AirLift Lite with HTU21D temperature/humidity sensor, optional YL-69 soil moisture sensor, and optional TSL2561 lux sensor.

## Hardware Required

- **Adafruit Metro M4 Express AirLift Lite** (with ESP32-WROOM-32E)
- **HTU21D Temperature & Humidity Sensor** (I2C)
- **YL-69 Soil Moisture Sensor** (optional, resistive soil hygrometer)
- **TSL2561 Lux Sensor** (optional, light sensor)
- **Jumper wires** or **JST/STEMMA QT connectors** for I2C connections
- **USB cable** for power and programming

## Wiring Diagram

### HTU21D Temperature & Humidity Sensor

Connect via I2C (I2C address: 0x40):

```
HTU21D Sensor      →    Metro M4 AirLift
=============            ================
VCC/VIN            →    3.3V
GND                →    GND
SCL                →    SCL (I2C Clock)
SDA                →    SDA (I2C Data)
```

Note: The Metro M4 AirLift has built-in 10K pull-up resistors on the I2C bus, so no external resistors are needed.

### TSL2561 Lux Sensor (Optional)

Connect via I2C (I2C address: 0x39 default, configurable to 0x29 or 0x49):

```
TSL2561 Sensor     →    Metro M4 AirLift
==============           ================
VCC/VDD            →    3.3V
GND                →    GND
SCL                →    SCL (I2C Clock) - share with HTU21D
SDA                →    SDA (I2C Data) - share with HTU21D
ADDR               →    Leave floating for 0x39, or GND for 0x29, or 3.3V for 0x49
INT                →    Not connected (optional interrupt pin)
```

**Important:** The TSL2561 is NOT waterproof. For outdoor use:
- Mount in a clear waterproof enclosure with a transparent window
- Position above the soil where it won't get splashed
- Use conformal coating for light water protection (but reduces light accuracy)

### YL-69 Soil Moisture Sensor (Optional)

The YL-69 consists of two parts:
1. **Probe** - The fork-shaped sensor that goes into the soil
2. **Module** - The small PCB with potentiometer that processes the signal

Connect the module to the Metro M4:

```
YL-69 Module       →    Metro M4 AirLift
============             ================
VCC                →    3.3V or 5V (both work)
GND                →    GND
AO (Analog Out)    →    A0 (or any analog pin: A0-A5)
```

Connect the probe to the module:
```
Probe wire         →    Module
==========              ======
(any wire)         →    S (Signal)
(any wire)         →    + (Plus)
```

**Important Notes about YL-69:**
- The sensor outputs HIGHER voltage when soil is DRY
- The sensor outputs LOWER voltage when soil is WET
- You can adjust the onboard potentiometer, but leave it at factory setting initially
- The DO (Digital Out) pin is not used in this project
- **Warning:** The YL-69 probe will corrode over time when continuously powered. For longer life, only power it during readings or use a capacitive sensor instead.

### I2C Connection Options

For making detachable/swappable sensor connections:

1. **JST-XH or JST-PH 4-pin connectors** - Popular, secure, requires crimping tool
2. **Dupont connectors** - Standard jumper wires, easiest for prototyping
3. **STEMMA QT / Qwiic connectors** - Best option, small JST-SH connectors, chainable, standard I2C pinout
4. **Screw terminal blocks** - Very secure, easy to swap without tools
5. **RJ11/RJ12 phone connectors** - Good for longer cable runs

**Recommended:** Use STEMMA QT/Qwiic if your sensors support it, or JST-XH for custom cables.

## Software Setup

### 1. Install CircuitPython

1. Download CircuitPython for Metro M4 AirLift from:
   https://circuitpython.org/board/metro_m4_airlift_lite/

2. Follow Adafruit's guide to install CircuitPython on your board:
   https://learn.adafruit.com/welcome-to-circuitpython/installing-circuitpython

3. After installation, the board will appear as a USB drive named `CIRCUITPY`

### 2. Install Required Libraries

Download the CircuitPython library bundle from:
https://circuitpython.org/libraries

Extract and copy these folders to the `lib` folder on your CIRCUITPY drive:

**Required for basic operation:**
- None! The project includes a custom `htu21d.py` driver for the HTU21D sensor

**Required for TSL2561 lux sensor (optional):**
- `adafruit_tsl2561.mpy` (or folder if not compiled)
- `adafruit_bus_device/` (folder)

**Required ONLY if WiFi is enabled:**
- `adafruit_esp32spi/` (folder)
- `adafruit_requests.mpy`

See `requirements.txt` for the complete list.

### 3. Copy Code to Board

Copy these files from this project to the root of your CIRCUITPY drive:
- `code.py` - Main program
- `config.py` - Configuration settings
- `htu21d.py` - Custom HTU21D sensor driver

### 4. Configure Settings

Edit `config.py` on the CIRCUITPY drive to adjust:
- `LOG_INTERVAL_SECONDS` - How often to log data (default: 300 = 5 minutes)
- `CSV_FILENAME` - Name of the CSV file (default: /data_log.csv)
- `SOIL_SENSOR_ENABLED` - Set to True/False to enable/disable soil sensor
- `SOIL_SENSOR_PIN` - Which analog pin the YL-69 is connected to (default: "A0")
- WiFi settings (optional, see below)

### 5. Calibrate Soil Moisture Sensor (If Using YL-69)

The soil sensor needs calibration for accurate percentage readings:

1. Set `SOIL_SENSOR_ENABLED = True` in `config.py`
2. Connect the sensor and run the code
3. Check the serial console output to see the raw values
4. Hold sensor in **dry air** and note the raw value (e.g., 45000)
5. Submerge sensor tips in **water** and note the raw value (e.g., 15000)
6. Update `config.py`:
   ```python
   SOIL_DRY_VALUE = 45000  # Your dry reading
   SOIL_WET_VALUE = 15000  # Your wet reading
   ```
7. Now the sensor will show 0% (dry) to 100% (wet) correctly

## Usage

### Basic Operation (No WiFi)

1. Wire up the sensor as shown above
2. Copy code files to CIRCUITPY drive
3. The logger will start automatically
4. Data is saved to `data_log.csv` on the CIRCUITPY drive
5. The onboard LED will blink briefly after each successful reading

**LED Indicators:**
- Single quick blink = Successful data log
- 5 fast blinks = Sensor error
- 10 very fast blinks = Unexpected error

### Viewing Your Data

1. Open the CIRCUITPY drive on your computer
2. Open `data_log.csv` in Excel, Google Sheets, or any text editor
3. Data format depends on sensors enabled:

**Without soil sensor:**
```csv
Timestamp,Temperature_F,Humidity_%
2025-11-18 10:00:00,74.21,65.20
2025-11-18 10:05:00,74.34,64.80
```

**With soil sensor:**
```csv
Timestamp,Temperature_F,Humidity_%,Soil_Raw,Soil_Moisture_%
2025-11-18 10:00:00,74.21,65.20,28450,55.3
2025-11-18 10:05:00,74.34,64.80,27890,56.1
```

Note: Temperature is displayed in Fahrenheit (°F).

### Enabling WiFi (Optional)

When you have your WiFi password:

1. Open `config.py` on the CIRCUITPY drive
2. Set `WIFI_ENABLED = True`
3. Fill in your WiFi credentials:
   ```python
   WIFI_SSID = "YourNetworkName"
   WIFI_PASSWORD = "YourPassword"
   ```
4. (Optional) Set `UPLOAD_ENDPOINT` to your server URL for cloud logging
5. Save the file - the board will automatically restart and connect to WiFi

## Storage Capacity

With 2 MB of storage on the Metro M4:

**Without soil sensor (~30 bytes per reading):**

| Log Interval | Approximate Storage Duration |
|-------------|------------------------------|
| 10 seconds  | ~7 days                      |
| 1 minute    | ~6 weeks                     |
| 5 minutes   | ~10 months                   |
| 10 minutes  | ~2.5 years                   |

**With soil sensor (~45 bytes per reading):**

| Log Interval | Approximate Storage Duration |
|-------------|------------------------------|
| 10 seconds  | ~5 days                      |
| 1 minute    | ~1 month                     |
| 5 minutes   | ~7 months                    |
| 10 minutes  | ~1.5 years                   |

## Troubleshooting

### HTU21D Sensor Not Found
- Check wiring connections
- Verify sensor is HTU21D (I2C address: 0x40)
- Try restarting the board
- Check that the custom `htu21d.py` driver is on the CIRCUITPY drive
- Use a different I2C sensor to test if I2C bus is working

### Soil Sensor Shows Incorrect Values
- **Sensor not calibrated**: Follow the calibration steps in section 5 above
- **Values stuck at 0% or 100%**: Calibration values are swapped or incorrect
- **Erratic readings**: Check wiring, especially the AO (analog out) connection
- **No readings**: Verify `SOIL_SENSOR_PIN` in config.py matches your wiring
- **Sensor corroding**: This is normal for YL-69. Consider capacitive sensors for long-term use

### File Write Errors
- Check available space on CIRCUITPY drive
- Ensure files are not open in another program
- Try deleting old log files

### WiFi Connection Failed
- Verify SSID and password are correct
- Check that ESP32 is properly seated on the board
- Ensure WiFi libraries are installed
- 2.4GHz WiFi only (5GHz not supported)

### Timestamp Resets to Default
- The Metro M4 doesn't have a battery-backed RTC
- Time will reset when power is removed
- With WiFi enabled, you could add NTP time sync

## Customization Ideas

- Add real-time clock module (DS3231) for accurate timestamps
- Add LCD display to show current readings
- Add SD card for additional storage
- Set up cloud dashboard (ThingSpeak, Adafruit IO, etc.)
- Add email/SMS alerts for temperature or moisture thresholds
- Upgrade to capacitive soil sensor for longer lifespan
- Add more sensors (pressure, light, pH, NPK, etc.)
- Power the soil sensor via a digital pin to reduce corrosion

## Resources

- [Adafruit Metro M4 AirLift Guide](https://learn.adafruit.com/adafruit-metro-m4-express-airlift-wifi)
- [SHT31 Sensor Guide](https://learn.adafruit.com/adafruit-sht31-d-temperature-and-humidity-sensor-breakout)
- [CircuitPython Documentation](https://docs.circuitpython.org/)
- [Adafruit CircuitPython Libraries](https://circuitpython.org/libraries)
- [Soil Moisture Sensor Tutorial](https://www.circuitbasics.com/arduino-soil-moisture-sensor/)

## TODO FOR LAUNCH

### Critical - Required for Deployment

- [ ] **Fix CSV Writing Issue**
  - Create `boot.py` to make filesystem writable by CircuitPython
  - Test that CSV file is created and written successfully
  - Document how to access files after boot.py is in place
  - **Note:** After this fix, you won't be able to edit files from computer while code is running

- [ ] **Change Logging Interval Back to Production**
  - Currently set to 5 seconds for testing
  - Change `LOG_INTERVAL_SECONDS` in `config.py` back to 300 (5 minutes) or desired interval

- [ ] **Disable Soil Sensor (if not using)**
  - Set `SOIL_SENSOR_ENABLED = False` in `config.py` to stop reading noise from floating pin
  - Or connect actual YL-69 sensor and calibrate

### Hardware Improvements

- [ ] **Add TSL2561 Lux Sensor**
  - Wire TSL2561 to I2C bus (share with HTU21D)
  - Install `adafruit_tsl2561` library to `lib` folder
  - Create custom driver or use Adafruit library
  - Update `code.py` to read lux values
  - Update `config.py` to enable/disable lux sensor
  - Update CSV format to include lux readings
  - Test sensor operation

- [ ] **Implement Better I2C Connectors**
  - Choose connector type (JST-XH, STEMMA QT, Dupont, etc.)
  - Purchase connectors and crimping tools (if needed)
  - Create cable assemblies for sensors
  - Test all connections for reliability
  - Make sensors easily swappable

- [ ] **Waterproof TSL2561 Lux Sensor**
  - Find/purchase clear waterproof enclosure
  - Mount sensor in enclosure with transparent window
  - Test that light readings are accurate through enclosure
  - Position sensor to avoid water splashing

### Testing & Calibration

- [ ] **Calibrate Soil Moisture Sensor (if using YL-69)**
  - Get dry reading (sensor in air)
  - Get wet reading (sensor in water)
  - Update `SOIL_DRY_VALUE` and `SOIL_WET_VALUE` in `config.py`
  - Verify percentage readings are accurate

- [ ] **Field Test All Sensors**
  - Run logger for 24 hours minimum
  - Verify all sensors report reasonable values
  - Check CSV file is being written correctly
  - Monitor for any errors or crashes
  - Verify LED blink patterns work correctly

- [ ] **Test Power Reliability**
  - Test logger with various power sources (USB, battery, wall adapter)
  - Verify logger restarts automatically after power loss
  - Check timestamp behavior after power cycle

### Optional Enhancements

- [ ] **Add Real-Time Clock (RTC)**
  - Purchase DS3231 or similar RTC module
  - Wire RTC to I2C bus
  - Update code to use RTC for accurate timestamps
  - Add coin cell battery for time persistence

- [ ] **Add WiFi Time Sync (NTP)**
  - Enable WiFi in `config.py`
  - Add NTP time synchronization code
  - Set RTC from NTP on startup
  - Handle WiFi connection failures gracefully

- [ ] **Implement Cloud Data Upload**
  - Choose cloud platform (Adafruit IO, ThingSpeak, custom server)
  - Set up account and get API keys
  - Configure `UPLOAD_ENDPOINT` in `config.py`
  - Test data upload functionality
  - Handle upload failures gracefully (keep logging locally)

- [ ] **Add Power Management for Soil Sensor**
  - Wire YL-69 power through a digital output pin
  - Only power sensor during readings to prevent corrosion
  - Update code to control sensor power

- [ ] **Add Status LED or Display**
  - Add RGB LED for better status indication
  - Or add small OLED display to show current readings
  - Update code to show sensor status visually

- [ ] **Upgrade to Capacitive Soil Sensor**
  - Replace YL-69 with capacitive sensor for longer lifespan
  - Update code and calibration for new sensor

- [ ] **Add More Sensors**
  - Atmospheric pressure (BMP280/BME280)
  - pH sensor
  - NPK sensor (nitrogen, phosphorus, potassium)
  - Water level sensor
  - Update code and CSV format accordingly

### Documentation

- [ ] **Create Wiring Photos**
  - Take clear photos of all connections
  - Document actual hardware setup
  - Add photos to README

- [ ] **Document Enclosure Design**
  - Design weatherproof enclosure for outdoor use
  - Document mounting method
  - Include ventilation for humidity sensor

- [ ] **Create User Manual**
  - Write step-by-step setup guide
  - Include troubleshooting flowchart
  - Add maintenance schedule

### Current Status

**Working:**
- ✅ HTU21D temperature/humidity sensor reading successfully
- ✅ Custom HTU21D driver implemented
- ✅ Temperature displayed in Fahrenheit
- ✅ YL-69 soil moisture sensor reading (but not calibrated/connected)
- ✅ Serial output displaying all readings every 5 seconds
- ✅ LED status indicators functional

**In Progress:**
- ⚠️ CSV writing (blocked by filesystem read-only issue)
- ⚠️ TSL2561 lux sensor (hardware available, not yet integrated)

**Not Started:**
- ❌ WiFi functionality
- ❌ Cloud upload
- ❌ Permanent connector solution
- ❌ Waterproofing/enclosure

## License

Free to use and modify for personal and educational purposes.
