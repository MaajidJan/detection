"""
3D Visualization Engine using PyOpenGL and Pygame
Renders 3D object based on sensor orientation
"""

import pygame
from pygame.locals import *
from OpenGL.GL import *
from OpenGL.GLU import *
import math
import config
from orientation import Quaternion
from models_3d import DroneModel, PlaneModel


class Renderer3D:
    """3D rendering engine for visualizing sensor orientation"""
    
    def __init__(self):
        self.window_width = config.WINDOW_WIDTH
        self.window_height = config.WINDOW_HEIGHT
        self.fps = config.FPS
        self.camera_distance = config.CAMERA_DISTANCE
        self.camera_angle_x = 20
        self.camera_angle_y = 45
        self.is_running = False
        self.clock = None
        
        # Display state
        self.show_axes = True
        self.show_grid = True
        self.wireframe_mode = False
        self.show_forces = config.SHOW_FORCES
        self.show_velocity = config.SHOW_VELOCITY
        self.show_hud = True
        self.model_type = config.MODEL_TYPE  # "board", "drone", or "plane"
        self.comparison_mode = config.SHOW_COMPARISON
        
        # Performance optimizations
        self.hud_update_counter = 0
        self.hud_update_frequency = 2  # Update HUD every N frames
        self.cached_hud_surface = None
        
        # Cached fonts (avoid recreation)
        self.font_cache = {}
        self.fonts_initialized = False
        
    def initialize(self) -> bool:
        """Initialize Pygame and OpenGL"""
        try:
            pygame.init()
            pygame.display.set_mode(
                (self.window_width, self.window_height),
                DOUBLEBUF | OPENGL
            )
            pygame.display.set_caption("ESP32-S3 MPU6050 3D Visualizer")
            
            self.clock = pygame.time.Clock()
            self._setup_opengl()
            self._init_fonts()
            self.is_running = True
            print("✓ 3D Renderer initialized")
            return True
        except Exception as e:
            print(f"✗ Failed to initialize renderer: {e}")
            return False
    
    def _setup_opengl(self):
        """Configure OpenGL settings - optimized"""
        glEnable(GL_DEPTH_TEST)
        glEnable(GL_LIGHTING)
        glEnable(GL_LIGHT0)
        glEnable(GL_COLOR_MATERIAL)
        glColorMaterial(GL_FRONT_AND_BACK, GL_AMBIENT_AND_DIFFUSE)
        
        # Simplified lighting for better performance
        glLightfv(GL_LIGHT0, GL_POSITION, (5, 5, 5, 1))
        glLightfv(GL_LIGHT0, GL_AMBIENT, (0.4, 0.4, 0.4, 1))
        glLightfv(GL_LIGHT0, GL_DIFFUSE, (0.7, 0.7, 0.7, 1))
        
        # Set up perspective
        glMatrixMode(GL_PROJECTION)
        gluPerspective(config.FOV, self.window_width / self.window_height,
                      config.NEAR_CLIP, config.FAR_CLIP)
        glMatrixMode(GL_MODELVIEW)
    
    def _init_fonts(self):
        """Initialize and cache fonts to avoid recreation"""
        self.font_cache = {
            'large': pygame.font.Font(None, 36),
            'medium': pygame.font.Font(None, 32),
            'small': pygame.font.Font(None, 24)
        }
        self.fonts_initialized = True
    
    def handle_events(self) -> bool:
        """Handle keyboard and mouse events. Returns False if should quit"""
        for event in pygame.event.get():
            if event.type == QUIT:
                return False
            elif event.type == KEYDOWN:
                if event.key == K_ESCAPE:
                    return False
                elif event.key == K_SPACE:
                    self.show_axes = not self.show_axes
                elif event.key == K_g:
                    self.show_grid = not self.show_grid
                elif event.key == K_w:
                    self.wireframe_mode = not self.wireframe_mode
                elif event.key == K_f:
                    self.show_forces = not self.show_forces
                elif event.key == K_v:
                    self.show_velocity = not self.show_velocity
                elif event.key == K_c:
                    self.comparison_mode = not self.comparison_mode
                    print(f"Comparison Mode: {'ON' if self.comparison_mode else 'OFF'}")
                elif event.key == K_m:
                    # Cycle through models
                    models = ["board", "drone", "plane"]
                    current_idx = models.index(self.model_type)
                    self.model_type = models[(current_idx + 1) % len(models)]
                    print(f"Model: {self.model_type.upper()}")
                elif event.key == K_h:
                    self.show_hud = not self.show_hud
                elif event.key == K_r:
                    # Reset camera
                    self.camera_angle_x = 20
                    self.camera_angle_y = 45
                    self.camera_distance = config.CAMERA_DISTANCE
        
        # Mouse controls for camera
        keys = pygame.key.get_pressed()
        if keys[K_LEFT]:
            self.camera_angle_y -= config.ROTATION_SPEED
        if keys[K_RIGHT]:
            self.camera_angle_y += config.ROTATION_SPEED
        if keys[K_UP]:
            self.camera_angle_x -= config.ROTATION_SPEED
        if keys[K_DOWN]:
            self.camera_angle_x += config.ROTATION_SPEED
        if keys[K_PLUS] or keys[K_EQUALS]:
            self.camera_distance = max(2, self.camera_distance - config.CAMERA_SPEED)
        if keys[K_MINUS]:
            self.camera_distance = min(15, self.camera_distance + config.CAMERA_SPEED)
        
        return True
    
    def clear(self):
        """Clear the screen"""
        bg = config.COLOR_BACKGROUND
        glClearColor(bg[0], bg[1], bg[2], 1.0)
        glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)
    
    def setup_camera(self):
        """Set up camera position"""
        glLoadIdentity()
        
        # Position camera
        cam_x = self.camera_distance * math.cos(math.radians(self.camera_angle_x)) * math.sin(math.radians(self.camera_angle_y))
        cam_y = self.camera_distance * math.sin(math.radians(self.camera_angle_x))
        cam_z = self.camera_distance * math.cos(math.radians(self.camera_angle_x)) * math.cos(math.radians(self.camera_angle_y))
        
        gluLookAt(cam_x, cam_y, cam_z,  # Camera position
                  0, 0, 0,  # Look at origin
                  0, 1, 0)  # Up vector
    
    def draw_grid(self, size: int = 10, step: int = 1):
        """Draw a grid on the ground plane"""
        if not self.show_grid:
            return
        
        glDisable(GL_LIGHTING)
        glColor3fv(config.COLOR_GRID)
        glBegin(GL_LINES)
        
        for i in range(-size, size + 1, step):
            glVertex3f(i, 0, -size)
            glVertex3f(i, 0, size)
            glVertex3f(-size, 0, i)
            glVertex3f(size, 0, i)
        
        glEnd()
        glEnable(GL_LIGHTING)
    
    def draw_axes(self, length: float = 2.0):
        """Draw coordinate axes with arrow tips"""
        if not self.show_axes:
            return
        
        glDisable(GL_LIGHTING)
        glLineWidth(4)
        
        # X-axis (Red)
        glColor3f(1.0, 0.0, 0.0)
        glBegin(GL_LINES)
        glVertex3f(0, 0, 0)
        glVertex3f(length, 0, 0)
        glEnd()
        
        # Y-axis (Green)
        glColor3f(0.0, 1.0, 0.0)
        glBegin(GL_LINES)
        glVertex3f(0, 0, 0)
        glVertex3f(0, length, 0)
        glEnd()
        
        # Z-axis (Blue)
        glColor3f(0.0, 0.0, 1.0)
        glBegin(GL_LINES)
        glVertex3f(0, 0, 0)
        glVertex3f(0, 0, length)
        glEnd()
        
        glLineWidth(1)
        glEnable(GL_LIGHTING)
    
    def draw_cube(self, size: float = 1.0):
        """Draw a 3D cube"""
        if self.wireframe_mode:
            glPolygonMode(GL_FRONT_AND_BACK, GL_LINE)
            glDisable(GL_LIGHTING)
        else:
            glPolygonMode(GL_FRONT_AND_BACK, GL_FILL)
            glEnable(GL_LIGHTING)
        
        glColor3fv(config.COLOR_OBJECT)
        
        vertices = [
            [-size, -size, -size], [size, -size, -size],
            [size, size, -size], [-size, size, -size],
            [-size, -size, size], [size, -size, size],
            [size, size, size], [-size, size, size]
        ]
        
        faces = [
            [0, 1, 2, 3], [4, 5, 6, 7],  # Front, Back
            [0, 1, 5, 4], [2, 3, 7, 6],  # Bottom, Top
            [0, 3, 7, 4], [1, 2, 6, 5]   # Left, Right
        ]
        
        normals = [
            [0, 0, -1], [0, 0, 1],
            [0, -1, 0], [0, 1, 0],
            [-1, 0, 0], [1, 0, 0]
        ]
        
        glBegin(GL_QUADS)
        for i, face in enumerate(faces):
            glNormal3fv(normals[i])
            for vertex in face:
                glVertex3fv(vertices[vertex])
        glEnd()
        
        glPolygonMode(GL_FRONT_AND_BACK, GL_FILL)
    
    def draw_board(self, width: float = 2.0, height: float = 0.2, depth: float = 3.0):
        """Draw a rectangular board (representing sensor board)"""
        if self.wireframe_mode:
            glPolygonMode(GL_FRONT_AND_BACK, GL_LINE)
            glDisable(GL_LIGHTING)
        else:
            glPolygonMode(GL_FRONT_AND_BACK, GL_FILL)
            glEnable(GL_LIGHTING)
        
        glColor3fv(config.COLOR_OBJECT)
        
        hw = width / 2
        hh = height / 2
        hd = depth / 2
        
        vertices = [
            [-hw, -hh, -hd], [hw, -hh, -hd],
            [hw, hh, -hd], [-hw, hh, -hd],
            [-hw, -hh, hd], [hw, -hh, hd],
            [hw, hh, hd], [-hw, hh, hd]
        ]
        
        faces = [
            [0, 1, 2, 3], [4, 5, 6, 7],
            [0, 1, 5, 4], [2, 3, 7, 6],
            [0, 3, 7, 4], [1, 2, 6, 5]
        ]
        
        normals = [
            [0, 0, -1], [0, 0, 1],
            [0, -1, 0], [0, 1, 0],
            [-1, 0, 0], [1, 0, 0]
        ]
        
        glBegin(GL_QUADS)
        for i, face in enumerate(faces):
            glNormal3fv(normals[i])
            for vertex in face:
                glVertex3fv(vertices[vertex])
        glEnd()
        
        glPolygonMode(GL_FRONT_AND_BACK, GL_FILL)
    
    def draw_vector(self, x: float, y: float, z: float, 
                   dx: float, dy: float, dz: float, 
                   color: tuple, scale: float = 1.0, label: str = ""):
        """Draw a 3D vector (arrow) from origin"""
        glDisable(GL_LIGHTING)
        glLineWidth(3)
        glColor3fv(color)
        
        # Scale the vector
        dx *= scale
        dy *= scale
        dz *= scale
        
        # Draw line
        glBegin(GL_LINES)
        glVertex3f(x, y, z)
        glVertex3f(x + dx, y + dy, z + dz)
        glEnd()
        
        # Draw arrowhead
        length = math.sqrt(dx**2 + dy**2 + dz**2)
        if length > 0.01:
            # Normalize direction
            ndx, ndy, ndz = dx/length, dy/length, dz/length
            
            # Arrow size
            arrow_size = min(0.2, length * 0.2)
            
            # Arrowhead
            glPushMatrix()
            glTranslatef(x + dx, y + dy, z + dz)
            
            # Simple cone for arrowhead
            glBegin(GL_LINES)
            # Create perpendicular vectors for arrow cone
            perp1_x = -ndy
            perp1_y = ndx
            perp1_z = 0
            
            for angle in range(0, 360, 45):
                rad = math.radians(angle)
                px = perp1_x * math.cos(rad) * arrow_size
                py = perp1_y * math.cos(rad) * arrow_size
                pz = math.sin(rad) * arrow_size
                
                glVertex3f(0, 0, 0)
                glVertex3f(px - ndx*arrow_size, py - ndy*arrow_size, pz - ndz*arrow_size)
            glEnd()
            
            glPopMatrix()
        
        glLineWidth(1)
        glEnable(GL_LIGHTING)
    
    def draw_forces(self, lift: float, drag: float, weight: float, 
                   roll: float, pitch: float, yaw: float):
        """Draw force vectors"""
        if not self.show_forces:
            return
        
        import math
        
        # Convert angles to radians
        roll_rad = math.radians(roll)
        pitch_rad = math.radians(pitch)
        
        scale = config.FORCE_SCALE
        
        # Weight (always downward)
        self.draw_vector(0, 0, 0, 0, -weight, 0, 
                        (1.0, 1.0, 0.0), scale, "Weight")
        
        # Lift (perpendicular to wing)
        lift_x = lift * math.sin(pitch_rad)
        lift_y = lift * math.cos(pitch_rad)
        self.draw_vector(0, 0, 0, lift_x, lift_y, 0, 
                        (0.0, 1.0, 1.0), scale, "Lift")
        
        # Drag (opposite to velocity)
        self.draw_vector(0, 0, 0, -drag * math.cos(pitch_rad), 
                        -drag * math.sin(pitch_rad), 0, 
                        (1.0, 0.5, 0.0), scale, "Drag")
    
    def draw_velocity_vector(self, vx: float, vy: float, vz: float):
        """Draw velocity vector"""
        if not self.show_velocity:
            return
        
        speed = math.sqrt(vx**2 + vy**2 + vz**2)
        if speed > 0.1:
            self.draw_vector(0, 0, 0, vx, vy, vz, 
                           (0.0, 1.0, 0.5), config.VELOCITY_SCALE, "Velocity")
    
    def draw_hud(self, airspeed: float, altitude: float, g_force: float,
                roll: float, pitch: float, yaw: float,
                 wind_speed: float, mass: float, pos_x: float = 0, pos_y: float = 0, pos_z: float = 0):
        """Draw Heads-Up Display with flight parameters (OPTIMIZED)"""
        if not self.show_hud:
            return
        
        # Skip HUD update on some frames for performance (update every N frames)
        self.hud_update_counter += 1
        if self.hud_update_counter < self.hud_update_frequency:
            return
        self.hud_update_counter = 0
        
        glDisable(GL_LIGHTING)
        glDisable(GL_DEPTH_TEST)
        
        # Setup 2D projection
        glMatrixMode(GL_PROJECTION)
        glPushMatrix()
        glLoadIdentity()
        glOrtho(0, self.window_width, self.window_height, 0, -1, 1)
        glMatrixMode(GL_MODELVIEW)
        glPushMatrix()
        glLoadIdentity()
        
        # Use cached fonts
        font = self.font_cache['medium']
        title_font = self.font_cache['large']
        small_font = self.font_cache['small']
        
        # Title
        self._render_text("FLIGHT DATA", 20, 20, (0, 255, 255), title_font)
        
        # HUD data with better formatting
        y_offset = 60
        
        # Status indicator
        status_color = (0, 255, 0) if airspeed > 0.1 else (255, 100, 0)
        status_text = "✓ ACTIVE" if airspeed > 0.1 else "⚠ STANDBY"
        self._render_text(status_text, 20, y_offset, status_color, font)
        y_offset += 35
        
        # Flight parameters with icons
        hud_data = [
            (f"AIRSPEED: {airspeed:.1f} m/s", (100, 200, 255)),
            (f"ALTITUDE: {altitude:.1f} m", (150, 255, 150)),
            (f"G-FORCE: {g_force:.2f} g", (255, 200, 100)),
            ("", None),  # Separator
            (f"ROLL: {roll:6.1f}°", (255, 100, 100)),
            (f"PITCH: {pitch:6.1f}°", (100, 255, 100)),
            ("", None),  # Separator
            (f"WIND: {wind_speed:.1f} m/s", (200, 200, 200)),
            (f"MASS: {mass:.1f} kg", (200, 200, 200)),
            ("", None),  # Separator
            (f"POS X: {pos_x:6.2f} m", (255, 255, 100)),
            (f"POS Y: {pos_y:6.2f} m", (255, 255, 100)),
            (f"POS Z: {pos_z:6.2f} m", (255, 255, 100))
        ]
        
        for line, color in hud_data:
            if line and color:
                self._render_text(line, 20, y_offset, color, font)
            y_offset += 30
        
        # Model type indicator
        model_text = f"MODEL: {self.model_type.upper()}"
        self._render_text(model_text, 20, y_offset + 10, (150, 150, 150), small_font)
        
        # Comparison mode indicator
        if self.comparison_mode:
            self._render_text("⚠ COMPARISON MODE ON", 20, y_offset + 40, (255, 255, 0), small_font)
        
        # Controls help at bottom
        help_text = [
            "CONTROLS: [M]odel | [C]ompare | [F]orces | [V]elocity | [H]UD | [G]rid"
        ]
        help_y = self.window_height - 50
        for line in help_text:
            self._render_text(line, 20, help_y, (120, 120, 120), small_font)
            help_y += 25
        
        # Restore matrices
        glPopMatrix()
        glMatrixMode(GL_PROJECTION)
        glPopMatrix()
        glMatrixMode(GL_MODELVIEW)
        
        glEnable(GL_DEPTH_TEST)
        glEnable(GL_LIGHTING)
    
    def _render_text(self, text: str, x: int, y: int, color: tuple, font):
        """Render text on screen"""
        text_surface = font.render(text, True, color)
        text_data = pygame.image.tostring(text_surface, "RGBA", True)
        
        glRasterPos2i(x, y)
        glDrawPixels(text_surface.get_width(), text_surface.get_height(),
                    GL_RGBA, GL_UNSIGNED_BYTE, text_data)
    
    def _draw_mode_overlay(self, manual_mode: bool, paused: bool, physics_data: dict):
        """Draw overlay showing current mode and manual controls"""
        glDisable(GL_LIGHTING)
        glDisable(GL_DEPTH_TEST)
        
        # Setup 2D projection
        glMatrixMode(GL_PROJECTION)
        glPushMatrix()
        glLoadIdentity()
        glOrtho(0, self.window_width, self.window_height, 0, -1, 1)
        glMatrixMode(GL_MODELVIEW)
        glPushMatrix()
        glLoadIdentity()
        
        # Draw semi-transparent background box
        if manual_mode:
            box_x, box_y = self.window_width - 320, 10
            box_w, box_h = 310, 240
            
            # Background
            glEnable(GL_BLEND)
            glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA)
            glColor4f(0.1, 0.1, 0.2, 0.85)
            glBegin(GL_QUADS)
            glVertex2f(box_x, box_y)
            glVertex2f(box_x + box_w, box_y)
            glVertex2f(box_x + box_w, box_y + box_h)
            glVertex2f(box_x, box_y + box_h)
            glEnd()
            
            # Border
            glColor4f(0.0, 0.8, 1.0, 1.0)
            glLineWidth(2)
            glBegin(GL_LINE_LOOP)
            glVertex2f(box_x, box_y)
            glVertex2f(box_x + box_w, box_y)
            glVertex2f(box_x + box_w, box_y + box_h)
            glVertex2f(box_x, box_y + box_h)
            glEnd()
            glDisable(GL_BLEND)
            
            # Text content
            font = self.font_cache['medium']
            small_font = self.font_cache['small']
            
            y_pos = box_y + 25
            self._render_text("🎮 MANUAL CONTROL", box_x + 15, y_pos, (0, 255, 255), font)
            
            y_pos += 40
            roll = physics_data.get('roll', 0) if physics_data else 0
            pitch = physics_data.get('pitch', 0) if physics_data else 0
            yaw = physics_data.get('yaw', 0) if physics_data else 0
            
            self._render_text(f"Roll:  {roll:7.1f}°", box_x + 20, y_pos, (255, 150, 150), small_font)
            y_pos += 25
            self._render_text(f"Pitch: {pitch:7.1f}°", box_x + 20, y_pos, (150, 255, 150), small_font)
            y_pos += 25
            self._render_text("Yaw:   DISABLED", box_x + 20, y_pos, (100, 100, 100), small_font)
            
            y_pos += 35
            self._render_text("CONTROLS:", box_x + 20, y_pos, (200, 200, 200), small_font)
            y_pos += 25
            self._render_text("Q/E - Roll", box_x + 25, y_pos, (180, 180, 180), small_font)
            y_pos += 22
            self._render_text("W/S - Pitch", box_x + 25, y_pos, (180, 180, 180), small_font)
            y_pos += 22
            self._render_text("0 - Reset Level", box_x + 25, y_pos, (180, 180, 180), small_font)
            y_pos += 22
            self._render_text("M - Exit Manual", box_x + 25, y_pos, (255, 200, 100), small_font)
        
        elif paused:
            # Simple pause indicator
            font = self.font_cache['large']
            pause_text = "⏸️  PAUSED"
            x_pos = self.window_width // 2 - 100
            y_pos = 30
            
            # Background
            glEnable(GL_BLEND)
            glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA)
            glColor4f(0.1, 0.1, 0.1, 0.8)
            glBegin(GL_QUADS)
            glVertex2f(x_pos - 20, y_pos - 10)
            glVertex2f(x_pos + 220, y_pos - 10)
            glVertex2f(x_pos + 220, y_pos + 40)
            glVertex2f(x_pos - 20, y_pos + 40)
            glEnd()
            glDisable(GL_BLEND)
            
            self._render_text(pause_text, x_pos, y_pos, (255, 200, 0), font)
        
        # Restore matrices
        glPopMatrix()
        glMatrixMode(GL_PROJECTION)
        glPopMatrix()
        glMatrixMode(GL_MODELVIEW)
        
        glEnable(GL_DEPTH_TEST)
        glEnable(GL_LIGHTING)
    
    def render_scene(self, quaternion: Quaternion, physics_data: dict = None):
        """Render the complete scene with object oriented by quaternion"""
        self.clear()
        self.setup_camera()
        
        # Draw static elements
        self.draw_grid()
        self.draw_axes()
        
        # Draw physics vectors if data provided
        if physics_data:
            # Draw forces
            if self.show_forces:
                self.draw_forces(
                    physics_data.get('lift', 0),
                    physics_data.get('drag', 0),
                    physics_data.get('weight', 0),
                    physics_data.get('roll', 0),
                    physics_data.get('pitch', 0),
                    physics_data.get('yaw', 0)
                )
            
            # Draw velocity
            if self.show_velocity:
                self.draw_velocity_vector(
                    physics_data.get('vx', 0),
                    physics_data.get('vy', 0),
                    physics_data.get('vz', 0)
                )
        
        # Draw oriented object at origin (for now, ignore physics position)
        glPushMatrix()
        
        # Apply quaternion rotation
        self.apply_quaternion_rotation(quaternion)
        
        # Choose model based on setting
        if self.model_type == "drone":
            DroneModel.draw(1.0)
        elif self.model_type == "plane":
            PlaneModel.draw(0.8)
        else:
            self.draw_board()
        
        glPopMatrix()
        
        # Draw HUD overlay
        if physics_data and self.show_hud:
            self.draw_hud(
                physics_data.get('airspeed', 0),
                physics_data.get('altitude', 0),
                physics_data.get('g_force', 1.0),
                physics_data.get('roll', 0),
                physics_data.get('pitch', 0),
                physics_data.get('yaw', 0),
                physics_data.get('wind_speed', 0),
                physics_data.get('mass', 0),
                physics_data.get('pos_x', 0),
                physics_data.get('pos_y', 0),
                physics_data.get('pos_z', 0)
            )
        
        pygame.display.flip()
        self.clock.tick(self.fps)
    
    def apply_quaternion_rotation(self, quaternion: Quaternion):
        """Apply quaternion rotation to current matrix"""
        # Convert quaternion to rotation matrix
        w, x, y, z = quaternion.w, quaternion.x, quaternion.y, quaternion.z
        
        matrix = [
            1 - 2*y*y - 2*z*z, 2*x*y - 2*z*w, 2*x*z + 2*y*w, 0,
            2*x*y + 2*z*w, 1 - 2*x*x - 2*z*z, 2*y*z - 2*x*w, 0,
            2*x*z - 2*y*w, 2*y*z + 2*x*w, 1 - 2*x*x - 2*y*y, 0,
            0, 0, 0, 1
        ]
        
        glMultMatrixf(matrix)
    
    def draw_text_2d(self, text: str, x: int, y: int, color=(255, 255, 255)):
        """Draw 2D text overlay (requires pygame font)"""
        font = pygame.font.Font(None, 36)
        text_surface = font.render(text, True, color)
        text_data = pygame.image.tostring(text_surface, "RGBA", True)
        
        glDisable(GL_LIGHTING)
        glMatrixMode(GL_PROJECTION)
        glPushMatrix()
        glLoadIdentity()
        glOrtho(0, self.window_width, 0, self.window_height, -1, 1)
        glMatrixMode(GL_MODELVIEW)
        glPushMatrix()
        glLoadIdentity()
        
        glRasterPos2f(x, self.window_height - y)
        glDrawPixels(text_surface.get_width(), text_surface.get_height(),
                    GL_RGBA, GL_UNSIGNED_BYTE, text_data)
        
        glPopMatrix()
        glMatrixMode(GL_PROJECTION)
        glPopMatrix()
        glMatrixMode(GL_MODELVIEW)
        glEnable(GL_LIGHTING)
    
    def cleanup(self):
        """Clean up resources"""
        pygame.quit()
        print("✓ Renderer cleaned up")
