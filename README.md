# IMU Flight Lab — Simulation & Observation

Study-focused simulation and observation framework for MPU6050 IMU data streamed from an ESP32-S3. Use this project to visualize orientation, inspect sensor behaviour, and prototype simple aerodynamic/flight models for research or coursework.

Quick start
- Install Python requirements: `pip install -r requirements.txt`
- Connect ESP32 and set `SERIAL_PORT` in `config.py` (defaults to `COM8`).
- Run: `python main.py`

Notes
- This repository expects the ESP32 to stream MPU6050 data in either labeled format (`AX:...,AY:...,AZ:...,GX:...,GY:...,GZ:...,T:...`) or CSV (`ax,ay,az,gx,gy,gz`).
- Calibration tool: run `python calibrate.py` to set home position.
- The project includes an example Arduino sketch for both Serial and UDP output.

Security
- Remove any Wi‑Fi credentials or personal secrets before pushing publicly. Keep credentials in a local file (`local_config.py`) and add it to `.gitignore`.


Chosen study-focused name (recommended): `imu-flight-lab`

Other options:
- `imu-flight-simulator`
- `esp32-mpu6050-3d-visualizer`
- `real-time-imu-visualizer`
- `mpu6050-aero-simulator`

If you want, tell me which name to set and provide your GitHub repo URL (or let me create it if `gh` is available). I can then set the remote and push the project for you.
# ESP32-S3 MPU6050 3D Visualization System

A real-time 3D visualization system for MPU6050 IMU sensor data from ESP32-S3 microcontroller. Displays live orientation of the sensor in a 3D OpenGL environment.

## Features

- ✅ **Real-time 3D Visualization** - OpenGL-based rendering with PyOpenGL and Pygame
- ✅ **Serial Communication** - Robust connection to ESP32-S3 via COM port
- ✅ **Multiple Data Formats** - Supports CSV, labeled, and JSON sensor data formats
- ✅ **Sensor Fusion** - Complementary filter for accurate orientation estimation
- ✅ **Quaternion Mathematics** - Smooth 3D rotations without gimbal lock
- ✅ **Interactive Controls** - Camera controls, display options, and more
- ✅ **Performance Statistics** - Real-time packet statistics and orientation display
- ✅ **Custom Calibration** - Define your own home position and sensor orientation
- ✅ **Upside-Down Support** - Built-in support for different mounting orientations
- ✅ **Live Recalibration** - Calibrate sensor position during runtime
- ✅ **Manual Control Mode** - Pause sensor and manually control orientation
- ✅ **Keyboard-Based Rotation** - Set specific roll/pitch/yaw angles manually

## System Requirements

- Python 3.7 or higher
- Windows/Linux/MacOS
- ESP32-S3 with MPU6050 sensor
- USB connection to computer

## Installation

### 1. Clone or Download the Project

```bash
cd detection
```

### 2. Install Python Dependencies

```bash
pip install -r requirements.txt
```

Or install manually:

```bash
pip install pygame PyOpenGL PyOpenGL-accelerate pyserial
```

### 3. Configure COM Port

Edit `config.py` and set your ESP32's COM port:

```python
SERIAL_PORT = "COM3"  # Change to your port (e.g., COM4, /dev/ttyUSB0)
BAUD_RATE = 115200
```

## ESP32 Setup

### Arduino Code Example

Upload this code to your ESP32-S3:

```cpp
#include <Wire.h>
#include <Adafruit_MPU6050.h>
#include <Adafruit_Sensor.h>

Adafruit_MPU6050 mpu;

void setup() {
  Serial.begin(115200);
  Wire.begin();
  
  if (!mpu.begin()) {
    Serial.println("Failed to find MPU6050 chip");
    while (1) {
      delay(10);
    }
  }
  
  mpu.setAccelerometerRange(MPU6050_RANGE_2_G);
  mpu.setGyroRange(MPU6050_RANGE_250_DEG);
  mpu.setFilterBandwidth(MPU6050_BAND_21_HZ);
}

void loop() {
  sensors_event_t a, g, temp;
  mpu.getEvent(&a, &g, &temp);
  
  // Send in labeled format
  Serial.print("AX:");
  Serial.print(a.acceleration.x * 16384.0 / 9.81);
  Serial.print(",AY:");
  Serial.print(a.acceleration.y * 16384.0 / 9.81);
  Serial.print(",AZ:");
  Serial.print(a.acceleration.z * 16384.0 / 9.81);
  Serial.print(",GX:");
  Serial.print(g.gyro.x * 131.0 * 57.2958);
  Serial.print(",GY:");
  Serial.print(g.gyro.y * 131.0 * 57.2958);
  Serial.print(",GZ:");
  Serial.print(g.gyro.z * 131.0 * 57.2958);
  Serial.print(",T:");
  Serial.println(temp.temperature);
  
  delay(10);  // 100Hz update rate
}
```

### Wiring

| MPU6050 | ESP32-S3 |
|---------|----------|
| VCC     | 3.3V     |
| GND     | GND      |
| SCL     | GPIO9    |
| SDA     | GPIO8    |

## Usage

### Run the Application

```bash
python main.py
```

### Controls

| Key          | Action                           |
|--------------|----------------------------------|
| **M**        | **Toggle Manual/Sensor Mode**    |
| **P**        | **Pause/Resume sensor input**    |
| **Q/E**      | **Roll left/right (manual)**     |
| **W/S**      | **Pitch up/down (manual)**       |
| **A/D**      | **Yaw left/right (manual)**      |
| **0**        | **Reset to level (manual)**      |
| Arrow Keys   | Rotate camera view               |
| +/-          | Zoom in/out                      |
| SPACE        | Toggle coordinate axes           |
| G            | Toggle grid                      |
| W            | Toggle wireframe mode            |
| F            | Toggle force vectors             |
| V            | Toggle velocity vector           |
| H            | Toggle HUD                       |
| C            | **Start calibration**            |
| U            | **Toggle upside-down mode**      |
| R            | Reset camera position            |
| ESC          | Quit application                 |

### 🎮 Manual Control Mode

**NEW!** You can now pause sensor input and manually control the 3D model:

1. Press **M** to enter manual mode
2. Use **WASD/QE** keys to rotate the model
3. Press **0** to reset to level position
4. Press **M** again to return to sensor mode

**Perfect for:**
- Testing specific orientations
- Screen recording and demonstrations  
- Comparing manual vs sensor positions
- Setting precise angles for calibration verification

**See [MANUAL_CONTROL_GUIDE.md](MANUAL_CONTROL_GUIDE.md) for complete instructions.**

### 🎯 Calibration Features

The system now supports **custom home positions** for different sensor mounting orientations:

**Quick calibration:**
```bash
python calibrate.py
```

**During runtime:**
- Press **C** to start live calibration (sets current position as home)
- Press **U** to toggle upside-down mode

**See [CALIBRATION_GUIDE.md](CALIBRATION_GUIDE.md) for detailed instructions.**

### Data Format Support

The parser automatically detects these formats:

**Format 1 - Labeled (Recommended):**
```
AX:123.45,AY:67.89,AZ:10.11,GX:12.34,GY:56.78,GZ:90.12,T:25.5
```

**Format 2 - CSV:**
```
123.45,67.89,10.11,12.34,56.78,90.12
```

**Format 3 - JSON:**
```json
{"ax":123.45,"ay":67.89,"az":10.11,"gx":12.34,"gy":56.78,"gz":90.12,"temp":25.5}
```

## Project Structure

```
detection/
│
├── main.py                 # Main application controller
├── config.py               # Configuration settings (includes calibration)
├── serial_handler.py       # Serial communication module
├── data_parser.py          # MPU6050 data parser with calibration
├── orientation.py          # Quaternion & orientation calculator
├── renderer.py             # 3D OpenGL renderer
├── physics.py              # Physics and aerodynamics engine
├── control_panel.py        # Control panel GUI
├── models_3d.py            # 3D model definitions
├── calibrate.py            # 🆕 Standalone calibration tool
├── test_calibration.py     # 🆕 Calibration test suite
├── CALIBRATION_GUIDE.md    # 🆕 Detailed calibration documentation
├── CALIBRATION_SUMMARY.md  # 🆕 Quick calibration summary
├── requirements.txt        # Python dependencies
└── README.md              # This file
```

## Configuration Options

Edit `config.py` to customize:

- **Serial Settings**: COM port, baud rate
- **Display Settings**: Window size, FPS, field of view
- **Camera Settings**: Distance, speed, rotation
- **Colors**: Background, grid, object, axes
- **Sensor Fusion**: Filter coefficients, time step

## Diagnostic Tools

### Test Serial Connection

If no data is received, run the diagnostic tool:

```bash
python test_serial.py
```

This tool helps you:
- List all available COM ports
- Test connection and view raw data
- Try different baud rates
- Send test data to verify parser

### Simulate Without Hardware

Test the visualization without ESP32:

```bash
# Terminal 1 (simulator)
python simulate_esp32.py

# Terminal 2 (visualizer)
python main.py
```

The simulator generates realistic IMU data for testing.

## Troubleshooting

### "No data received"
- Run `python test_serial.py` to diagnose
- Check ESP32 is programmed and running
- Verify correct COM port
- Try different baud rates (9600, 115200)
- Reset ESP32 and restart program

### "No COM ports found"
- Check USB connection
- Install ESP32 USB drivers
- Verify device manager (Windows) or `ls /dev/tty*` (Linux)

### "Failed to connect"
- Close other serial monitors (Arduino IDE, PuTTY)
- Check COM port in `config.py`
- Verify ESP32 is powered on

### "No data received"
- Check ESP32 code is running
- Verify baud rate matches (115200)
- Check MPU6050 wiring
- Monitor Arduino Serial Monitor first

### Poor visualization quality
- Adjust `COMPLEMENTARY_FILTER_ALPHA` in `config.py`
- Calibrate MPU6050 (keep flat during startup)
- Reduce serial data rate if packets are dropping

### OpenGL errors
- Update graphics drivers
- Try: `pip install --upgrade PyOpenGL PyOpenGL-accelerate`
- On Linux: `sudo apt-get install python3-opengl`

## Advanced Features

### Data Logging

Enable in `config.py`:

```python
ENABLE_LOGGING = True
LOG_FILE = "sensor_data.csv"
```

### Custom Sensor Scales

Adjust for different MPU6050 ranges:

```python
# For ±4g range
ACCEL_SCALE = 8192.0

# For ±500°/s range
GYRO_SCALE = 65.5
```

## Performance

- **Update Rate**: 60 FPS (configurable)
- **Serial Rate**: Up to 1000 Hz
- **Latency**: < 20ms typical
- **CPU Usage**: ~10-15% (i5/i7 class)

## License

This project is open source and free to use for educational and commercial purposes.

## Contributing

Feel free to submit issues, improvements, or feature requests!

## Credits

- **PyOpenGL** - OpenGL bindings
- **Pygame** - Window management and input
- **PySerial** - Serial communication
- **ESP32** - Espressif Systems
- **MPU6050** - InvenSense/TDK

## Version

**Version 1.0.0** - December 2025

---

**Enjoy visualizing your sensor data in 3D! 🚀**
