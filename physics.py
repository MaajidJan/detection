"""
Physics and Aerodynamics Simulation Module
Calculates forces, torques, and aerodynamic effects
"""

import math
from dataclasses import dataclass
from typing import Tuple
import config


@dataclass
class PhysicsState:
    """Physics state of the object"""
    # Position
    x: float = 0.0
    y: float = 0.0
    z: float = 0.0
    
    # Velocity (m/s)
    vx: float = 0.0
    vy: float = 0.0
    vz: float = 0.0
    
    # Angular velocity (rad/s)
    omega_x: float = 0.0
    omega_y: float = 0.0
    omega_z: float = 0.0
    
    # Forces (N)
    force_x: float = 0.0
    force_y: float = 0.0
    force_z: float = 0.0
    
    # Torques (N·m)
    torque_x: float = 0.0
    torque_y: float = 0.0
    torque_z: float = 0.0


@dataclass
class AerodynamicForces:
    """Aerodynamic forces acting on the object"""
    lift: float = 0.0
    drag: float = 0.0
    side_force: float = 0.0
    
    # Force components in world frame
    fx: float = 0.0
    fy: float = 0.0
    fz: float = 0.0


class AerodynamicsEngine:
    """Advanced aerodynamics simulation"""
    
    def __init__(self):
        # Object properties
        self.mass = config.OBJECT_MASS  # kg
        self.moment_of_inertia = config.MOMENT_OF_INERTIA  # kg·m²
        
        # Aerodynamic properties
        self.wing_area = config.WING_AREA  # m²
        self.wing_span = config.WING_SPAN  # m
        self.chord = config.CHORD  # m
        self.aspect_ratio = self.wing_span ** 2 / self.wing_area
        
        # Coefficients
        self.cl_alpha = config.CL_ALPHA  # Lift coefficient slope
        self.cd_0 = config.CD_0  # Zero-lift drag coefficient
        self.cd_induced_factor = config.CD_INDUCED_FACTOR
        
        # Environmental
        self.air_density = config.AIR_DENSITY  # kg/m³
        self.wind_x = config.WIND_X  # m/s
        self.wind_y = config.WIND_Y
        self.wind_z = config.WIND_Z
        self.gravity = config.GRAVITY  # m/s²
        
        # State
        self.physics_state = PhysicsState()
        self.aero_forces = AerodynamicForces()
        
        # Cached values for performance
        self._cached_gravity_force = self.mass * self.gravity
        self._pi_aspect_oswald = math.pi * self.aspect_ratio * config.OSWALD_EFFICIENCY
        
    def set_wind(self, wx: float, wy: float, wz: float):
        """Set wind velocity"""
        self.wind_x = wx
        self.wind_y = wy
        self.wind_z = wz
    
    def calculate_airspeed(self, vx: float, vy: float, vz: float) -> Tuple[float, float, float, float]:
        """Calculate relative airspeed and angle of attack"""
        # Relative velocity (object velocity - wind)
        rel_vx = vx - self.wind_x
        rel_vy = vy - self.wind_y
        rel_vz = vz - self.wind_z
        
        airspeed = math.sqrt(rel_vx**2 + rel_vy**2 + rel_vz**2)
        
        return airspeed, rel_vx, rel_vy, rel_vz
    
    def calculate_angle_of_attack(self, pitch: float, vx: float, vz: float, vy: float = 0.0) -> float:
        """Calculate angle of attack from pitch and velocity"""
        if abs(vx) < 0.01 and abs(vz) < 0.01:
            return 0.0
        
        # Flight path angle
        flight_path_angle = math.atan2(vy, vx)
        
        # Angle of attack = pitch - flight path angle
        aoa = pitch - flight_path_angle
        return aoa
    
    def calculate_lift_drag(self, airspeed: float, angle_of_attack: float) -> Tuple[float, float]:
        """Calculate lift and drag forces (OPTIMIZED)"""
        if airspeed < 0.1:
            return 0.0, 0.0
        
        # Dynamic pressure (pre-calculate constant)
        q = 0.5 * self.air_density * airspeed * airspeed  # Avoid ** operator
        
        # Lift coefficient (linear approximation)
        cl = self.cl_alpha * angle_of_attack
        cl = max(-1.5, min(1.5, cl))  # Stall limits
        
        # Induced drag coefficient (use cached value)
        cl_squared = cl * cl
        cd_induced = cl_squared / self._pi_aspect_oswald
        
        # Total drag coefficient
        cd = self.cd_0 + cd_induced
        
        # Forces
        q_wing = q * self.wing_area
        lift = q_wing * cl
        drag = q_wing * cd
        
        return lift, drag
    
    def update(self, roll: float, pitch: float, yaw: float, 
               accel_x: float, accel_y: float, accel_z: float,
               gyro_x: float, gyro_y: float, gyro_z: float, dt: float):
        """Update physics simulation (OPTIMIZED)"""
        
        # Convert angles to radians (use constants to reduce calculations)
        roll_rad = roll * 0.017453292519943295  # math.radians cached
        pitch_rad = pitch * 0.017453292519943295
        yaw_rad = yaw * 0.017453292519943295
        
        # Update angular velocities from gyro
        self.physics_state.omega_x = gyro_x * 0.017453292519943295
        self.physics_state.omega_y = gyro_y * 0.017453292519943295
        self.physics_state.omega_z = gyro_z * 0.017453292519943295
        
        # Calculate total acceleration including gravity
        # Convert body frame accelerations to world frame
        cos_yaw = math.cos(yaw_rad)
        sin_yaw = math.sin(yaw_rad)
        
        ax_world = accel_x * cos_yaw - accel_z * sin_yaw
        ay_world = accel_y - self.gravity
        az_world = accel_x * sin_yaw + accel_z * cos_yaw
        
        # Calculate airspeed
        airspeed, rel_vx, rel_vy, rel_vz = self.calculate_airspeed(
            self.physics_state.vx, self.physics_state.vy, self.physics_state.vz
        )
        
        # Calculate angle of attack
        aoa = self.calculate_angle_of_attack(pitch_rad, rel_vx, rel_vz, rel_vy)
        
        # Calculate aerodynamic forces
        lift, drag = self.calculate_lift_drag(airspeed, aoa)
        
        # Transform forces to world frame
        if airspeed > 0.1:
            # Normalize velocity (reuse airspeed calculation)
            inv_airspeed = 1.0 / airspeed
            norm_vx = rel_vx * inv_airspeed
            norm_vy = rel_vy * inv_airspeed
            norm_vz = rel_vz * inv_airspeed
            
            # Drag force (opposite to velocity)
            drag_fx = -drag * norm_vx
            drag_fy = -drag * norm_vy
            drag_fz = -drag * norm_vz
            
            # Lift force (perpendicular to velocity, in pitch plane)
            sin_pitch = math.sin(pitch_rad)
            cos_pitch = math.cos(pitch_rad)
            lift_fx = lift * sin_pitch
            lift_fy = lift * cos_pitch
            lift_fz = 0
            
            self.aero_forces.fx = drag_fx + lift_fx
            self.aero_forces.fy = drag_fy + lift_fy
            self.aero_forces.fz = drag_fz + lift_fz
        else:
            self.aero_forces.fx = 0
            self.aero_forces.fy = 0
            self.aero_forces.fz = 0
        
        self.aero_forces.lift = lift
        self.aero_forces.drag = drag
        
        # Total forces (use cached gravity force)
        total_fx = self.aero_forces.fx
        total_fy = self.aero_forces.fy - self._cached_gravity_force
        total_fz = self.aero_forces.fz
        
        # Update velocities (F = ma, pre-calculate mass inverse)
        inv_mass = 1.0 / self.mass
        ax = total_fx * inv_mass
        ay = total_fy * inv_mass
        az = total_fz * inv_mass
        
        self.physics_state.vx += ax * dt
        self.physics_state.vy += ay * dt
        self.physics_state.vz += az * dt
        
        # Update positions
        self.physics_state.x += self.physics_state.vx * dt
        self.physics_state.y += self.physics_state.vy * dt
        self.physics_state.z += self.physics_state.vz * dt
        
        # Store forces
        self.physics_state.force_x = total_fx
        self.physics_state.force_y = total_fy
        self.physics_state.force_z = total_fz
    
    def get_airspeed(self) -> float:
        """Get current airspeed"""
        airspeed, _, _, _ = self.calculate_airspeed(
            self.physics_state.vx, self.physics_state.vy, self.physics_state.vz
        )
        return airspeed
    
    def get_g_force(self, accel_x: float, accel_y: float, accel_z: float) -> float:
        """Calculate G-force from accelerometer"""
        g = math.sqrt(accel_x**2 + accel_y**2 + accel_z**2)
        return g
    
    def reset(self):
        """Reset physics state"""
        self.physics_state = PhysicsState()
        self.aero_forces = AerodynamicForces()
