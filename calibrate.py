"""
Quick Calibration Tool
Run this to calibrate your sensor's home position
"""

import time
import config
from serial_handler import SerialHandler
from data_parser import DataParser

def main():
    print("=" * 60)
    print("MPU6050 Calibration Tool")
    print("=" * 60)
    print("\nThis tool will help you set a custom home position.")
    print("The home position is the reference point for all movements.\n")
    
    # Connect to serial
    serial = SerialHandler()
    parser = DataParser()
    
    print(f"Connecting to {config.SERIAL_PORT}...")
    if not serial.connect():
        print("✗ Failed to connect. Check your serial port.")
        return
    
    serial.start_reading()
    time.sleep(2)
    
    # Check if receiving data
    test = serial.get_data()
    if not test:
        print("✗ No data received. Make sure ESP32 is running.")
        serial.disconnect()
        return
    
    print("✓ Connected and receiving data\n")
    
    # Show current orientation preset options
    print("ORIENTATION PRESETS:")
    print("  1. Normal (sensor right-side up)")
    print("  2. Upside-down (sensor flipped)")
    print("  3. Custom (manual axis configuration)")
    
    choice = input("\nSelect orientation preset (1-3) [1]: ").strip() or "1"
    
    if choice == "2":
        parser.set_upside_down_mode()
    elif choice == "3":
        print("\nEnter axis multipliers (1 for normal, -1 to flip):")
        ax = int(input("  Accel X: ") or "1")
        ay = int(input("  Accel Y: ") or "1")
        az = int(input("  Accel Z: ") or "1")
        gx = int(input("  Gyro X: ") or "1")
        gy = int(input("  Gyro Y: ") or "1")
        gz = int(input("  Gyro Z: ") or "1")
        parser.set_sensor_orientation(ax, ay, az, gx, gy, gz)
    
    # Calibrate home position
    print("\n" + "=" * 60)
    input("Place sensor in HOME position and press Enter...")
    print("\nCalibrating...")
    
    parser.start_calibration()
    
    # Collect samples
    samples_collected = 0
    while samples_collected < config.CALIBRATION_SAMPLES:
        raw_data = serial.get_data()
        if raw_data:
            data = parser.parse(raw_data)
            if data and parser.calibration_mode:
                if parser.collect_calibration_sample(data):
                    break
                samples_collected = len(parser.calibration_samples)
                # Progress indicator
                progress = int((samples_collected / config.CALIBRATION_SAMPLES) * 40)
                bar = "█" * progress + "░" * (40 - progress)
                print(f"\r  [{bar}] {samples_collected}/{config.CALIBRATION_SAMPLES}", end="", flush=True)
        time.sleep(0.01)
    
    print("\n")
    
    # Generate config code
    if parser.home_position:
        print("=" * 60)
        print("Add this to your config.py file:")
        print("=" * 60)
        print(f"\nHOME_POSITION = {{")
        print(f"    'accel_x': {parser.home_position['accel_x']:.0f},")
        print(f"    'accel_y': {parser.home_position['accel_y']:.0f},")
        print(f"    'accel_z': {parser.home_position['accel_z']:.0f},")
        print(f"    'gyro_x': {parser.home_position['gyro_x']:.0f},")
        print(f"    'gyro_y': {parser.home_position['gyro_y']:.0f},")
        print(f"    'gyro_z': {parser.home_position['gyro_z']:.0f}")
        print(f"}}")
        
        if choice == "2":
            print(f"\nACCEL_ORIENTATION = {{'x': -1, 'y': -1, 'z': -1}}")
            print(f"GYRO_ORIENTATION = {{'x': -1, 'y': -1, 'z': -1}}")
        elif choice == "3":
            print(f"\nACCEL_ORIENTATION = {{'x': {ax}, 'y': {ay}, 'z': {az}}}")
            print(f"GYRO_ORIENTATION = {{'x': {gx}, 'y': {gy}, 'z': {gz}}}")
        
        print(f"\nENABLE_CALIBRATION = True")
        print("=" * 60)
    
    serial.disconnect()
    print("\n✓ Calibration complete!")

if __name__ == "__main__":
    main()
