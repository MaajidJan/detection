"""
MPU6050 Data Parser
Parses incoming sensor data from ESP32
"""

import re
from typing import Optional, Dict
from dataclasses import dataclass
import config


@dataclass
class MPU6050Data:
    """Container for MPU6050 sensor data"""
    accel_x: float = 0.0
    accel_y: float = 0.0
    accel_z: float = 0.0
    gyro_x: float = 0.0
    gyro_y: float = 0.0
    gyro_z: float = 0.0
    temperature: float = 0.0
    timestamp: float = 0.0
    
    def normalize_accel(self):
        """Normalize accelerometer data (convert to g)"""
        self.accel_x /= config.ACCEL_SCALE
        self.accel_y /= config.ACCEL_SCALE
        self.accel_z /= config.ACCEL_SCALE
    
    def normalize_gyro(self):
        """Normalize gyroscope data (convert to degrees/s)"""
        self.gyro_x /= config.GYRO_SCALE
        self.gyro_y /= config.GYRO_SCALE
        self.gyro_z /= config.GYRO_SCALE


class DataParser:
    """Parse sensor data from various formats"""
    
    def __init__(self):
        # Expected formats:
        # Format 1: "AX:123.45,AY:67.89,AZ:10.11,GX:12.34,GY:56.78,GZ:90.12,T:25.5"
        # Format 2: "123.45,67.89,10.11,12.34,56.78,90.12"
        # Format 3: JSON format
        self.format1_pattern = re.compile(
            r'AX:([-\d.]+),AY:([-\d.]+),AZ:([-\d.]+),GX:([-\d.]+),GY:([-\d.]+),GZ:([-\d.]+)(?:,T:([-\d.]+))?'
        )
        self.last_valid_data: Optional[MPU6050Data] = None
    
    def parse(self, data_string: str) -> Optional[MPU6050Data]:
        """Parse data string and return MPU6050Data object"""
        if not data_string:
            return None
        
        # Try Format 1 (labeled)
        parsed = self._parse_format1(data_string)
        if parsed:
            return parsed
        
        # Try Format 2 (comma-separated values)
        parsed = self._parse_format2(data_string)
        if parsed:
            return parsed
        
        # Try Format 3 (JSON)
        parsed = self._parse_json(data_string)
        if parsed:
            return parsed
        
        return None
    
    def _parse_format1(self, data: str) -> Optional[MPU6050Data]:
        """Parse labeled format: AX:1.0,AY:2.0,..."""
        match = self.format1_pattern.search(data)
        if match:
            try:
                sensor_data = MPU6050Data(
                    accel_x=float(match.group(1)),
                    accel_y=float(match.group(2)),
                    accel_z=float(match.group(3)),
                    gyro_x=float(match.group(4)),
                    gyro_y=float(match.group(5)),
                    gyro_z=float(match.group(6)),
                    temperature=float(match.group(7)) if match.group(7) else 0.0
                )
                sensor_data.normalize_accel()
                sensor_data.normalize_gyro()
                self.last_valid_data = sensor_data
                return sensor_data
            except (ValueError, IndexError):
                return None
        return None
    
    def _parse_format2(self, data: str) -> Optional[MPU6050Data]:
        """Parse CSV format: 1.0,2.0,3.0,4.0,5.0,6.0"""
        try:
            values = [float(x.strip()) for x in data.split(',')]
            if len(values) >= 6:
                sensor_data = MPU6050Data(
                    accel_x=values[0],
                    accel_y=values[1],
                    accel_z=values[2],
                    gyro_x=values[3],
                    gyro_y=values[4],
                    gyro_z=values[5],
                    temperature=values[6] if len(values) > 6 else 0.0
                )
                sensor_data.normalize_accel()
                sensor_data.normalize_gyro()
                self.last_valid_data = sensor_data
                return sensor_data
        except (ValueError, IndexError):
            return None
        return None
    
    def _parse_json(self, data: str) -> Optional[MPU6050Data]:
        """Parse JSON format"""
        try:
            import json
            json_data = json.loads(data)
            
            # Make sure json_data is a dictionary, not an int or string
            if not isinstance(json_data, dict):
                return None
            
            sensor_data = MPU6050Data(
                accel_x=float(json_data.get('ax', 0)),
                accel_y=float(json_data.get('ay', 0)),
                accel_z=float(json_data.get('az', 0)),
                gyro_x=float(json_data.get('gx', 0)),
                gyro_y=float(json_data.get('gy', 0)),
                gyro_z=float(json_data.get('gz', 0)),
                temperature=float(json_data.get('temp', 0))
            )
            sensor_data.normalize_accel()
            sensor_data.normalize_gyro()
            self.last_valid_data = sensor_data
            return sensor_data
        except (ValueError, KeyError, json.JSONDecodeError, TypeError, AttributeError):
            return None
    
    def get_last_valid_data(self) -> Optional[MPU6050Data]:
        """Return the last successfully parsed data"""
        return self.last_valid_data
    
    def apply_calibration(self, data: MPU6050Data) -> MPU6050Data:
        """Apply home position offset and orientation transforms"""
        if not self.is_calibrated or not self.home_position:
            return data
        
        # Apply home position offsets (remove bias)
        data.accel_x = (data.accel_x - self.home_position['accel_x']) * self.accel_orientation['x']
        data.accel_y = (data.accel_y - self.home_position['accel_y']) * self.accel_orientation['y']
        data.accel_z = (data.accel_z - self.home_position['accel_z']) * self.accel_orientation['z']
        
        data.gyro_x = (data.gyro_x - self.home_position['gyro_x']) * self.gyro_orientation['x']
        data.gyro_y = (data.gyro_y - self.home_position['gyro_y']) * self.gyro_orientation['y']
        data.gyro_z = (data.gyro_z - self.home_position['gyro_z']) * self.gyro_orientation['z']
        
        return data
    
    def start_calibration(self):
        """Start collecting samples for calibration"""
        self.calibration_mode = True
        self.calibration_samples = []
        print(f"\n📍 Calibration started. Place sensor in HOME position.")
        print(f"   Collecting {config.CALIBRATION_SAMPLES} samples...")
    
    def collect_calibration_sample(self, data: MPU6050Data) -> bool:
        """Collect a sample for calibration. Returns True when done."""
        if not self.calibration_mode:
            return False
        
        self.calibration_samples.append({
            'accel_x': data.accel_x,
            'accel_y': data.accel_y,
            'accel_z': data.accel_z,
            'gyro_x': data.gyro_x,
            'gyro_y': data.gyro_y,
            'gyro_z': data.gyro_z
        })
        
        if len(self.calibration_samples) >= config.CALIBRATION_SAMPLES:
            self._finalize_calibration()
            return True
        
        return False
    
    def _finalize_calibration(self):
        """Calculate average and set as home position"""
        if not self.calibration_samples:
            return
        
        # Calculate averages
        avg = {
            'accel_x': sum(s['accel_x'] for s in self.calibration_samples) / len(self.calibration_samples),
            'accel_y': sum(s['accel_y'] for s in self.calibration_samples) / len(self.calibration_samples),
            'accel_z': sum(s['accel_z'] for s in self.calibration_samples) / len(self.calibration_samples),
            'gyro_x': sum(s['gyro_x'] for s in self.calibration_samples) / len(self.calibration_samples),
            'gyro_y': sum(s['gyro_y'] for s in self.calibration_samples) / len(self.calibration_samples),
            'gyro_z': sum(s['gyro_z'] for s in self.calibration_samples) / len(self.calibration_samples)
        }
        
        self.home_position = avg
        self.is_calibrated = True
        self.calibration_mode = False
        
        print(f"\n✓ Calibration complete!")
        print(f"   Home Position Set:")
        print(f"   Accel: X={avg['accel_x']:.0f}, Y={avg['accel_y']:.0f}, Z={avg['accel_z']:.0f}")
        print(f"   Gyro:  X={avg['gyro_x']:.0f}, Y={avg['gyro_y']:.0f}, Z={avg['gyro_z']:.0f}")
        print(f"\n   Add these to config.py HOME_POSITION to save permanently.\n")
    
    def set_sensor_orientation(self, accel_x=1, accel_y=1, accel_z=1, gyro_x=1, gyro_y=1, gyro_z=1):
        """Set sensor orientation multipliers (1 or -1 for each axis)"""
        self.accel_orientation = {'x': accel_x, 'y': accel_y, 'z': accel_z}
        self.gyro_orientation = {'x': gyro_x, 'y': gyro_y, 'z': gyro_z}
        print(f"✓ Sensor orientation updated")
    
    def set_upside_down_mode(self):
        """Quick preset for upside-down mounting"""
        self.set_sensor_orientation(
            accel_x=-1, accel_y=-1, accel_z=-1,
            gyro_x=-1, gyro_y=-1, gyro_z=-1
        )
        print("✓ Upside-down mode activated")
