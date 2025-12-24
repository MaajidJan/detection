"""
Quaternion and Orientation Calculator
Implements sensor fusion for 3D orientation
"""

import math
from dataclasses import dataclass
import config


@dataclass
class Quaternion:
    """Quaternion representation for 3D rotations"""
    w: float = 1.0
    x: float = 0.0
    y: float = 0.0
    z: float = 0.0
    
    def normalize(self):
        """Normalize the quaternion"""
        norm = math.sqrt(self.w**2 + self.x**2 + self.y**2 + self.z**2)
        if norm > 0:
            self.w /= norm
            self.x /= norm
            self.y /= norm
            self.z /= norm
    
    def to_euler(self) -> tuple:
        """Convert quaternion to Euler angles (roll, pitch, yaw) in degrees"""
        # Roll (x-axis rotation)
        sinr_cosp = 2 * (self.w * self.x + self.y * self.z)
        cosr_cosp = 1 - 2 * (self.x**2 + self.y**2)
        roll = math.atan2(sinr_cosp, cosr_cosp)
        
        # Pitch (y-axis rotation)
        sinp = 2 * (self.w * self.y - self.z * self.x)
        if abs(sinp) >= 1:
            pitch = math.copysign(math.pi / 2, sinp)
        else:
            pitch = math.asin(sinp)
        
        # Yaw (z-axis rotation)
        siny_cosp = 2 * (self.w * self.z + self.x * self.y)
        cosy_cosp = 1 - 2 * (self.y**2 + self.z**2)
        yaw = math.atan2(siny_cosp, cosy_cosp)
        
        return (math.degrees(roll), math.degrees(pitch), math.degrees(yaw))
    
    @staticmethod
    def from_euler(roll: float, pitch: float, yaw: float):
        """Create quaternion from Euler angles (in radians)"""
        cy = math.cos(yaw * 0.5)
        sy = math.sin(yaw * 0.5)
        cp = math.cos(pitch * 0.5)
        sp = math.sin(pitch * 0.5)
        cr = math.cos(roll * 0.5)
        sr = math.sin(roll * 0.5)
        
        return Quaternion(
            w=cr * cp * cy + sr * sp * sy,
            x=sr * cp * cy - cr * sp * sy,
            y=cr * sp * cy + sr * cp * sy,
            z=cr * cp * sy - sr * sp * cy
        )


class OrientationCalculator:
    """Calculate 3D orientation from IMU data using complementary filter"""
    
    def __init__(self, alpha: float = config.COMPLEMENTARY_FILTER_ALPHA):
        self.alpha = alpha  # Complementary filter coefficient
        self.alpha_inv = 1.0 - alpha  # Cache inverse for performance
        self.quaternion = Quaternion()
        self.roll = 0.0
        self.pitch = 0.0
        self.yaw = 0.0
        self.dt = config.DT
        self.deg_to_rad = 0.017453292519943295  # Cache conversion factor
        
    def update(self, accel_x: float, accel_y: float, accel_z: float,
               gyro_x: float, gyro_y: float, gyro_z: float, dt: float = None):
        """
        Update orientation using accelerometer and gyroscope data (OPTIMIZED)
        
        Args:
            accel_x, accel_y, accel_z: Accelerometer readings in g
            gyro_x, gyro_y, gyro_z: Gyroscope readings in degrees/s
            dt: Time step in seconds
        """
        if dt is None:
            dt = self.dt
        
        # Convert gyro to radians/s (use cached conversion)
        gyro_x_rad = gyro_x * self.deg_to_rad
        gyro_y_rad = gyro_y * self.deg_to_rad
        gyro_z_rad = gyro_z * self.deg_to_rad
        
        # Calculate angles from accelerometer
        accel_roll = math.atan2(accel_y, accel_z)
        # Optimize pitch calculation - avoid sqrt when possible
        accel_pitch = math.atan2(-accel_x, math.sqrt(accel_y*accel_y + accel_z*accel_z))
        
        # Integrate gyroscope data (SWAPPED PITCH AND YAW, INVERTED)
        self.roll -= gyro_x_rad * dt  # Inverted
        self.yaw -= gyro_y_rad * dt  # Was pitch, now yaw, inverted
        self.pitch -= gyro_z_rad * dt  # Was yaw, now pitch, inverted
        
        # Apply complementary filter (use cached alpha_inv)
        self.roll = self.alpha * self.roll + self.alpha_inv * (-accel_roll)  # Inverted
        self.yaw = self.alpha * self.yaw + self.alpha_inv * (-accel_pitch)  # Was pitch, now yaw, inverted
        # Pitch now tracked from gyro_z
        
        # Normalize angles to prevent unbounded growth
        # Roll: keep between -π and +π (-180° to +180°)
        while self.roll > math.pi:
            self.roll -= 2 * math.pi
        while self.roll < -math.pi:
            self.roll += 2 * math.pi
        
        # Pitch: clamp between -π/2 and +π/2 (-90° to +90°)
        if self.pitch > math.pi / 2:
            self.pitch = math.pi / 2
        elif self.pitch < -math.pi / 2:
            self.pitch = -math.pi / 2
        
        # Update quaternion
        self.quaternion = Quaternion.from_euler(self.roll, self.pitch, self.yaw)
        self.quaternion.normalize()
    
    def get_euler_angles(self) -> tuple:
        """Get current orientation as Euler angles (roll, pitch, yaw) in degrees"""
        return (math.degrees(self.roll), math.degrees(self.pitch), math.degrees(self.yaw))
    
    def get_quaternion(self) -> Quaternion:
        """Get current orientation as quaternion"""
        return self.quaternion
    
    def reset(self):
        """Reset orientation to initial state"""
        self.quaternion = Quaternion()
        self.roll = 0.0
        self.pitch = 0.0
        self.yaw = 0.0
