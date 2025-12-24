
"""
Main Application Controller
ESP32-S3 MPU6050 3D Visualization System with Aerodynamics
"""

import time
import sys
import math
from typing import Optional
import config
from serial_handler import SerialHandler
from data_parser import DataParser, MPU6050Data
from orientation import OrientationCalculator, Quaternion
from renderer import Renderer3D
from physics import AerodynamicsEngine
from control_panel import ControlPanel


class Application:
    """Main application controller"""
    
    def __init__(self):
        self.serial = SerialHandler()
        self.parser = DataParser()
        self.orientation = OrientationCalculator()
        self.renderer = Renderer3D()
        self.physics = AerodynamicsEngine()
        self.control_panel = ControlPanel(self.physics)
        
        self.is_running = False
        self.last_update_time = time.time()
        self.frame_count = 0
        self.fps_display_timer = time.time()
        
        # Statistics
        self.total_packets = 0
        self.valid_packets = 0
        self.error_packets = 0
        
        # Comparison mode
        self.comparison_mode = config.SHOW_COMPARISON
        self.ideal_orientation = OrientationCalculator()
        
        # Performance tracking
        self.last_data_time = time.time()
        self.actual_fps = 0
        
    def initialize(self) -> bool:
        """Initialize all systems"""
        print("=" * 60)
        print("ESP32-S3 MPU6050 3D Visualization System")
        print("=" * 60)
        
        # List available COM ports
        print("\nAvailable COM Ports:")
        ports = SerialHandler.list_available_ports()
        for i, port in enumerate(ports, 1):
            print(f"  {i}. {port}")
        
        if not ports:
            print("✗ No COM ports found!")
            return False
        
        # Option to change port
        print(f"\nDefault port: {config.SERIAL_PORT}")
        try:
            choice = input("Press Enter to use default, or enter port name (e.g., COM3): ").strip()
            if choice:
                self.serial.port = choice
        except:
            pass
        
        # Connect to serial port
        print("\nConnecting to serial port...")
        if not self.serial.connect():
            print("✗ Failed to connect. Check:")
            print("  - ESP32 is connected")
            print("  - Correct COM port in config.py")
            print("  - No other program is using the port")
            return False
        
        # Start reading data
        self.serial.start_reading()
        
        # Wait a moment and check if data is coming
        print("Checking for incoming data...")
        time.sleep(2)
        test_data = self.serial.get_data()
        if test_data:
            print(f"✓ Receiving data: {test_data[:60]}...")
        else:
            print("⚠ WARNING: No data received yet")
            print("  - Make sure ESP32 is programmed and running")
            print("  - Check COM port and baud rate")
            print("  - Run 'python test_serial.py' for diagnostics")
            print("  - Or run 'python simulate_esp32.py' to test without hardware")
        
        # Initialize 3D renderer
        print("\nInitializing 3D renderer...")
        if not self.renderer.initialize():
            self.serial.disconnect()
            return False
        # Start control panel
        print("\nStarting control panel...")
        self.control_panel.start()
        
        
        print("\n" + "=" * 60)
        print("CONTROLS:")
        print("  Arrow Keys  : Rotate camera")
        print("  +/-         : Zoom in/out")
        print("  SPACE       : Toggle axes")
        print("  G           : Toggle grid")
        print("  F           : Toggle force vectors")
        print("  V           : Toggle velocity vector")
        print("  H           : Toggle HUD")
        print("  W           : Toggle wireframe")
        print("  R           : Reset camera")
        print("  ESC         : Quit")
        print("=" * 60)
        print("\nSystem ready! Waiting for data...\n")
        
        self.is_running = True
        return True
    
    def process_sensor_data(self, data: MPU6050Data):
        """Process and update orientation from sensor data"""
        current_time = time.time()
        dt = current_time - self.last_update_time
        self.last_update_time = current_time
        
        # Update orientation calculator
        self.orientation.update(
            data.accel_x, data.accel_y, data.accel_z,
            
            data.gyro_x, data.gyro_y, data.gyro_z,
            dt
        )
        
        # Get current orientation
        roll, pitch, yaw = self.orientation.get_euler_angles()
        
        # Update physics simulation
        self.physics.update(
            roll, pitch, yaw,
            data.accel_x, data.accel_y, data.accel_z,
            data.gyro_x, data.gyro_y, data.gyro_z,
            dt
        )
    
    def update(self):
        """Main update loop - process data and render (OPTIMIZED)"""
        # Batch process multiple data packets for better throughput
        raw_data_list = self.serial.get_all_data(max_count=5)  # Process up to 5 packets per frame
        
        if raw_data_list:  # Only process if we have data
            for raw_data in raw_data_list:
                self.total_packets += 1
                
                # Parse data
                sensor_data = self.parser.parse(raw_data)
                
                if sensor_data:
                    self.last_data_time = time.time()
                    self.process_sensor_data(sensor_data)
                    self.valid_packets += 1
                else:
                    self.error_packets += 1
        
        # Get current state for rendering
        quaternion = self.orientation.get_quaternion()
        roll, pitch, yaw = self.orientation.get_euler_angles()
        
        # Prepare physics data for rendering
        g_force = self.physics.get_g_force(
            self.parser.last_valid_data.accel_x if self.parser.last_valid_data else 0,
            self.parser.last_valid_data.accel_y if self.parser.last_valid_data else 0,
            self.parser.last_valid_data.accel_z if self.parser.last_valid_data else 0
        )
        
        wind_speed = math.sqrt(
            self.physics.wind_x**2 + 
            self.physics.wind_y**2 + 
            self.physics.wind_z**2
        )
        
        physics_data = {
            'roll': roll,
            'pitch': pitch,
            'yaw': yaw,
            'lift': self.physics.aero_forces.lift,
            'drag': self.physics.aero_forces.drag,
            'weight': self.physics.mass * self.physics.gravity,
            'vx': self.physics.physics_state.vx,
            'vy': self.physics.physics_state.vy,
            'vz': self.physics.physics_state.vz,
            'airspeed': self.physics.get_airspeed(),
            'altitude': self.physics.physics_state.y,
            'g_force': g_force,
            'wind_speed': wind_speed,
            'mass': self.physics.mass,
            'pos_x': self.physics.physics_state.x,
            'pos_y': self.physics.physics_state.y,
            'pos_z': self.physics.physics_state.z
        }
        
        # Render scene ONCE per frame (removed duplicate call)
        self.renderer.render_scene(quaternion, physics_data)
        
        # Display statistics periodically
        self.frame_count += 1
        if time.time() - self.fps_display_timer >= config.STATS_UPDATE_INTERVAL:
            self._display_statistics()
            self.fps_display_timer = time.time()
    
    def _display_statistics(self):
        """Display statistics in terminal"""
        roll, pitch, yaw = self.orientation.get_euler_angles()
        success_rate = (self.valid_packets / self.total_packets * 100) if self.total_packets > 0 else 0
        
        # Calculate actual latency
        latency = (time.time() - self.last_data_time) * 1000 if self.total_packets > 0 else 0
        
        status = "🟢 REAL-TIME" if latency < 50 else "🟡 DELAYED" if latency < 200 else "🔴 SLOW"
        
        print(f"{status} | Roll: {roll:7.2f}° | Pitch: {pitch:7.2f}° | "
              f"Latency: {latency:.0f}ms | Packets: {self.total_packets} | Success: {success_rate:.1f}%")
        
        if self.comparison_mode:
            ideal_roll, ideal_pitch, ideal_yaw = self.ideal_orientation.get_euler_angles()
            print(f"    IDEAL | Roll: {ideal_roll:7.2f}° | Pitch: {ideal_pitch:7.2f}° | Yaw: {ideal_yaw:7.2f}°")
            print(f"    ERROR | Roll: {abs(roll-ideal_roll):7.2f}° | Pitch: {abs(pitch-ideal_pitch):7.2f}° | Yaw: {abs(yaw-ideal_yaw):7.2f}°")
    
    def run(self):
        """Main application loop"""
        if not self.initialize():
            return
        
        try:
            while self.is_running:
                # Handle input events
                if not self.renderer.handle_events():
                    self.is_running = False
                    break
                
                # Update and render - wrap in try-except to continue on errors
                try:
                    self.update()
                except Exception as e:
                    # Log error but continue running
                    print(f"⚠ Error in update (continuing): {e}")
                    # Optional: uncomment for debugging
                    # import traceback
                    # traceback.print_exc()
                
        except KeyboardInterrupt:
            print("\n\n✓ Interrupted by user")
        except Exception as e:
            print(f"\n✗ Critical Error: {e}")
            import traceback
            traceback.print_exc()
        finally:
            self.cleanup()
    
    def handle_custom_keys(self):
        """Handle custom keyboard shortcuts"""
        import pygame
        
        keys = pygame.key.get_pressed()
        
        # P key - Toggle pause
        if keys[pygame.K_p]:
            if not hasattr(self, '_p_key_pressed'):
                self._p_key_pressed = True
                self.paused = not self.paused
                if self.manual_mode and not self.paused:
                    self.manual_mode = False
                print(f"\n{'⏸️  PAUSED' if self.paused else '▶️  RESUMED'}")
        else:
            self._p_key_pressed = False
        
        # M key - Toggle manual mode
        if keys[pygame.K_m]:
            if not hasattr(self, '_m_key_pressed'):
                self._m_key_pressed = True
                self.manual_mode = not self.manual_mode
                if self.manual_mode:
                    self.paused = True
                    # Initialize with current orientation
                    self.manual_roll, self.manual_pitch, self.manual_yaw = self.orientation.get_euler_angles()
                    print("\n🎮 MANUAL MODE - Use WASD/QE/Arrow keys to control")
                else:
                    self.paused = False
                    print("\n📡 SENSOR MODE")
        else:
            self._m_key_pressed = False
        
        # Manual control keys (only active in manual mode)
        if self.manual_mode:
            # Q/E - Roll
            if keys[pygame.K_q]:
                self.manual_roll -= self.angle_step
                self.manual_roll = max(-180, self.manual_roll)
            if keys[pygame.K_e]:
                self.manual_roll += self.angle_step
                self.manual_roll = min(180, self.manual_roll)
            
            # W/S - Pitch (in manual mode)
            if keys[pygame.K_w]:
                self.manual_pitch += self.angle_step
                self.manual_pitch = min(90, self.manual_pitch)
            if keys[pygame.K_s]:
                self.manual_pitch -= self.angle_step
                self.manual_pitch = max(-90, self.manual_pitch)
            
            # A/D - Yaw (DISABLED - no magnetometer)
            # if keys[pygame.K_a]:
            #     self.manual_yaw -= self.angle_step
            #     if self.manual_yaw < -180:
            #         self.manual_yaw += 360
            # if keys[pygame.K_d]:
            #     self.manual_yaw += self.angle_step
            #     if self.manual_yaw > 180:
            #         self.manual_yaw -= 360
            self.manual_yaw = 0.0  # Keep at 0
            
            # 0 - Reset to level
            if keys[pygame.K_0]:
                if not hasattr(self, '_0_key_pressed'):
                    self._0_key_pressed = True
                    self.manual_roll = 0.0
                    self.manual_pitch = 0.0
                    self.manual_yaw = 0.0
                    print("\n↺ Reset to level (0°, 0°, 0°)")
            else:
                self._0_key_pressed = False
        
        # C key - Start calibration (check if just pressed, not held)
        if keys[pygame.K_c]:
            if not hasattr(self, '_c_key_pressed'):
                self._c_key_pressed = True
                print("\n🎯 Starting calibration...")
                self.parser.start_calibration()
                self.orientation.reset()  # Reset orientation
        else:
            self._c_key_pressed = False
        
        # U key - Toggle upside-down mode (check if just pressed, not held)
        if keys[pygame.K_u]:
            if not hasattr(self, '_u_key_pressed'):
                self._u_key_pressed = True
                if self.parser.accel_orientation['x'] == 1:
                    self.parser.set_upside_down_mode()
                else:
                    self.parser.set_sensor_orientation()  # Reset to normal
                    print("✓ Normal orientation restored")
        else:
            self._u_key_pressed = False
    
    def cleanup(self):
        """Clean up resources"""
        print("\nShutting down...")
        self.is_running = False
        
        # Stop control panel
        self.control_panel.stop()
        
        # Disconnect serial
        self.serial.disconnect()
        
        # Clean up renderer
        self.renderer.cleanup()
        
        # Final statistics
        print("\n" + "=" * 60)
        print("SESSION STATISTICS:")
        print(f"  Total Packets: {self.total_packets}")
        print(f"  Valid Packets: {self.valid_packets}")
        print(f"  Error Packets: {self.error_packets}")
        if self.total_packets > 0:
            print(f"  Success Rate: {self.valid_packets / self.total_packets * 100:.2f}%")
        print("=" * 60)
        print("\n✓ Application closed")


def main():
    """Entry point"""
    app = Application()
    app.run()


if __name__ == "__main__":
    main()
