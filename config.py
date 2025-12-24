"""
Configuration settings for ESP32-S3 MPU6050 3D Visualization System
"""

# Serial Communication Settings
SERIAL_PORT = "COM8"  # Change to your ESP32 COM port
BAUD_RATE = 115200
TIMEOUT = 1.0

# MPU6050 Settings
ACCEL_SCALE = 16384.0  # For ±2g range
GYRO_SCALE = 131.0     # For ±250°/s range

# 3D Visualization Settings
WINDOW_WIDTH = 1280
WINDOW_HEIGHT = 720
FPS = 120  # Increased from 60 for real-time responsiveness
FOV = 45
NEAR_CLIP = 0.1
FAR_CLIP = 50.0

# Camera Settings
CAMERA_DISTANCE = 5.0
CAMERA_SPEED = 0.1
ROTATION_SPEED = 2.0

# Colors (RGB)
COLOR_BACKGROUND = (0.1, 0.1, 0.15)
COLOR_GRID = (0.3, 0.3, 0.3)
COLOR_OBJECT = (0.2, 0.6, 1.0)
COLOR_AXES_X = (1.0, 0.0, 0.0)
COLOR_AXES_Y = (0.0, 1.0, 0.0)
COLOR_AXES_Z = (0.0, 0.0, 1.0)

# Sensor Fusion Settings
COMPLEMENTARY_FILTER_ALPHA = 0.98
DT = 0.01  # Time step in seconds

# Comparison Mode
SHOW_COMPARISON = False  # Show ideal vs real values
STATS_UPDATE_INTERVAL = 0.25  # Update stats every 0.25 seconds (was 0.5)

# Data Logging
ENABLE_LOGGING = False
LOG_FILE = "sensor_data.csv"

# Physics and Aerodynamics Settings
OBJECT_MASS = 1.5  # kg (weight of object/drone/plane)
MOMENT_OF_INERTIA = 0.03  # kg·m² (rotational inertia)

# Aerodynamic Properties (wing/plane characteristics)
WING_AREA = 0.5  # m² (wing surface area)
WING_SPAN = 1.0  # m (wingspan)
CHORD = 0.2  # m (wing chord length)

# Aerodynamic Coefficients
CL_ALPHA = 5.0  # Lift coefficient slope (per radian)
CD_0 = 0.025  # Zero-lift drag coefficient
CD_INDUCED_FACTOR = 0.05  # Induced drag factor
OSWALD_EFFICIENCY = 0.8  # Oswald efficiency factor

# Environmental Conditions
AIR_DENSITY = 1.225  # kg/m³ (sea level)
GRAVITY = 9.81  # m/s²
WIND_X = 0.0  # m/s (wind velocity in X direction)
WIND_Y = 0.0  # m/s (wind velocity in Y direction)
WIND_Z = 0.0  # m/s (wind velocity in Z direction)

# Force Visualization
SHOW_FORCES = True
FORCE_SCALE = 0.1  # Scale factor for force vectors
SHOW_VELOCITY = True
VELOCITY_SCALE = 0.2

# 3D Model Settings
MODEL_TYPE = "drone"  # Options: "board", "drone", "plane"
SHOW_SHADOWS = True
SMOOTH_SHADING = True
