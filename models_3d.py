"""
Enhanced 3D Models for Better Visualization
Creates drone and plane models instead of simple board
"""

from OpenGL.GL import *
from OpenGL.GLU import *
import math


def _draw_sphere(radius, slices=8, stacks=8):
    """Draw a sphere using gluSphere (optimized for performance)"""
    quad = gluNewQuadric()
    gluSphere(quad, radius, slices, stacks)
    gluDeleteQuadric(quad)


class DroneModel:
    """3D Drone model with propellers"""
    
    @staticmethod
    def draw(size=1.0):
        """Draw a quadcopter drone"""
        glPushMatrix()
        
        # Enable lighting for better appearance
        glEnable(GL_LIGHTING)
        glEnable(GL_LIGHT0)
        glEnable(GL_COLOR_MATERIAL)
        glColorMaterial(GL_FRONT_AND_BACK, GL_AMBIENT_AND_DIFFUSE)
        
        # Set material properties
        glMaterialfv(GL_FRONT, GL_SPECULAR, [0.5, 0.5, 0.5, 1.0])
        glMaterialf(GL_FRONT, GL_SHININESS, 32.0)
        
        # Central body (carbon fiber look)
        glColor3f(0.1, 0.1, 0.15)
        DroneModel._draw_rounded_box(0, 0, 0, size*0.4, size*0.15, size*0.4)
        
        # Battery compartment
        glColor3f(0.8, 0.7, 0.1)
        DroneModel._draw_box(0, -size*0.05, 0, size*0.25, size*0.08, size*0.15)
        
        # Arms (4 directions) - carbon fiber tubes
        arm_length = size * 0.9
        arm_thickness = size * 0.06
        
        glColor3f(0.15, 0.15, 0.2)
        # Front arm (red marker)
        glColor3f(0.3, 0.1, 0.1)
        DroneModel._draw_rounded_arm(arm_length/2, 0, 0, arm_length, arm_thickness)
        # Back arm
        glColor3f(0.15, 0.15, 0.2)
        DroneModel._draw_rounded_arm(-arm_length/2, 0, 0, arm_length, arm_thickness)
        # Left arm
        DroneModel._draw_rounded_arm(0, 0, arm_length/2, arm_thickness, arm_length)
        # Right arm
        DroneModel._draw_rounded_arm(0, 0, -arm_length/2, arm_thickness, arm_length)
        
        # Motors and propellers at each corner
        motor_positions = [
            (arm_length, 0, 0),      # Front
            (-arm_length, 0, 0),     # Back
            (0, 0, arm_length),      # Left
            (0, 0, -arm_length)      # Right
        ]
        
        # CW and CCW propeller colors (realistic)
        prop_colors = [(0.1, 0.1, 0.1, 0.7), (0.1, 0.1, 0.1, 0.7), 
                      (0.1, 0.1, 0.1, 0.7), (0.1, 0.1, 0.1, 0.7)]
        
        for i, (x, y, z) in enumerate(motor_positions):
            # Motor housing (metallic)
            glColor3f(0.5, 0.5, 0.55)
            glPushMatrix()
            glTranslatef(x, y, z)
            quad = gluNewQuadric()
            gluCylinder(quad, size*0.1, size*0.08, size*0.12, 20, 1)
            # Motor top
            glTranslatef(0, 0, size*0.12)
            gluDisk(quad, 0, size*0.08, 20, 1)
            glPopMatrix()
            
            # Propeller (with transparency)
            glEnable(GL_BLEND)
            glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA)
            glColor4fv(prop_colors[i])
            DroneModel._draw_propeller(x, y + size*0.13, z, size*0.5)
            glDisable(GL_BLEND)
        
        # LED indicators
        glColor3f(0, 1, 0)  # Green front LED
        glPushMatrix()
        glTranslatef(arm_length*0.3, size*0.06, 0)
        _draw_sphere(size*0.05, 6, 6)  # Reduced detail for performance
        glPopMatrix()
        
        glColor3f(1, 0, 0)  # Red back LED
        glPushMatrix()
        glTranslatef(-arm_length*0.3, size*0.06, 0)
        _draw_sphere(size*0.05, 6, 6)  # Reduced detail for performance
        glPopMatrix()
        
        glPopMatrix()
    
    @staticmethod
    def _draw_rounded_box(x, y, z, width, height, depth):
        """Draw a rounded box (capsule-like)"""
        glPushMatrix()
        glTranslatef(x, y, z)
        glScalef(width, height, depth)
        
        # Draw as scaled cube with smooth shading
        glBegin(GL_QUADS)
        # Front
        glNormal3f(0, 0, 1)
        glVertex3f(-0.5, -0.5, 0.5)
        glVertex3f(0.5, -0.5, 0.5)
        glVertex3f(0.5, 0.5, 0.5)
        glVertex3f(-0.5, 0.5, 0.5)
        # Back
        glNormal3f(0, 0, -1)
        glVertex3f(-0.5, -0.5, -0.5)
        glVertex3f(-0.5, 0.5, -0.5)
        glVertex3f(0.5, 0.5, -0.5)
        glVertex3f(0.5, -0.5, -0.5)
        # Top
        glNormal3f(0, 1, 0)
        glVertex3f(-0.5, 0.5, -0.5)
        glVertex3f(-0.5, 0.5, 0.5)
        glVertex3f(0.5, 0.5, 0.5)
        glVertex3f(0.5, 0.5, -0.5)
        # Bottom
        glNormal3f(0, -1, 0)
        glVertex3f(-0.5, -0.5, -0.5)
        glVertex3f(0.5, -0.5, -0.5)
        glVertex3f(0.5, -0.5, 0.5)
        glVertex3f(-0.5, -0.5, 0.5)
        # Right
        glNormal3f(1, 0, 0)
        glVertex3f(0.5, -0.5, -0.5)
        glVertex3f(0.5, 0.5, -0.5)
        glVertex3f(0.5, 0.5, 0.5)
        glVertex3f(0.5, -0.5, 0.5)
        # Left
        glNormal3f(-1, 0, 0)
        glVertex3f(-0.5, -0.5, -0.5)
        glVertex3f(-0.5, -0.5, 0.5)
        glVertex3f(-0.5, 0.5, 0.5)
        glVertex3f(-0.5, 0.5, -0.5)
        glEnd()
        glPopMatrix()
    
    @staticmethod
    def _draw_rounded_arm(x, y, z, length, thickness):
        """Draw rounded arm using cylinder (optimized)"""
        glPushMatrix()
        glTranslatef(x, y, z)
        glRotatef(90, 0, 1, 0)
        quad = gluNewQuadric()
        gluCylinder(quad, thickness/2, thickness/2, length, 8, 1)  # Reduced from 12 to 8
        gluDeleteQuadric(quad)
        glPopMatrix()
    
    @staticmethod
    def _draw_box(x, y, z, width, height, depth):
        """Draw a 3D box"""
        w, h, d = width/2, height/2, depth/2
        glPushMatrix()
        glTranslatef(x, y, z)
        
        vertices = [
            [-w, -h, -d], [w, -h, -d], [w, h, -d], [-w, h, -d],
            [-w, -h, d], [w, -h, d], [w, h, d], [-w, h, d]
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
        
        glPopMatrix()
    
    @staticmethod
    def _draw_propeller(x, y, z, radius):
        """Draw propeller blades"""
        glPushMatrix()
        glTranslatef(x, y, z)
        
        # Two blades crossing
        blade_width = radius * 0.15
        blade_thickness = 0.02
        
        glBegin(GL_QUADS)
        # Blade 1
        glVertex3f(-radius, 0, -blade_width/2)
        glVertex3f(radius, 0, -blade_width/2)
        glVertex3f(radius, 0, blade_width/2)
        glVertex3f(-radius, 0, blade_width/2)
        
        # Blade 2
        glVertex3f(-blade_width/2, 0, -radius)
        glVertex3f(blade_width/2, 0, -radius)
        glVertex3f(blade_width/2, 0, radius)
        glVertex3f(-blade_width/2, 0, radius)
        glEnd()
        
        glPopMatrix()


class PlaneModel:
    """3D Airplane model"""
    
    @staticmethod
    def draw(size=1.0):
        """Draw a simple airplane"""
        glPushMatrix()
        
        # Fuselage
        glColor3f(0.2, 0.6, 1.0)
        PlaneModel._draw_fuselage(size)
        
        # Wings
        glColor3f(0.3, 0.7, 1.0)
        PlaneModel._draw_wings(size)
        
        # Tail
        glColor3f(0.25, 0.65, 1.0)
        PlaneModel._draw_tail(size)
        
        # Cockpit
        glColor3f(0.1, 0.1, 0.3)
        glPushMatrix()
        glTranslatef(size*0.8, size*0.15, 0)
        _draw_sphere(size*0.2, 16, 16)
        glPopMatrix()
        
        glPopMatrix()
    
    @staticmethod
    def _draw_fuselage(size):
        """Draw airplane fuselage"""
        quad = gluNewQuadric()
        glPushMatrix()
        glRotatef(90, 0, 1, 0)
        gluCylinder(quad, size*0.15, size*0.1, size*2, 16, 1)
        glPopMatrix()
    
    @staticmethod
    def _draw_wings(size):
        """Draw wings"""
        wing_length = size * 2.5
        wing_width = size * 0.4
        wing_thickness = size * 0.05
        
        glBegin(GL_QUADS)
        # Left wing
        glVertex3f(-size*0.3, -wing_thickness/2, -wing_length/2)
        glVertex3f(size*0.3, -wing_thickness/2, -wing_length/2)
        glVertex3f(size*0.2, -wing_thickness/2, 0)
        glVertex3f(-size*0.2, -wing_thickness/2, 0)
        
        # Right wing
        glVertex3f(-size*0.2, -wing_thickness/2, 0)
        glVertex3f(size*0.2, -wing_thickness/2, 0)
        glVertex3f(size*0.3, -wing_thickness/2, wing_length/2)
        glVertex3f(-size*0.3, -wing_thickness/2, wing_length/2)
        glEnd()
    
    @staticmethod
    def _draw_tail(size):
        """Draw tail section"""
        tail_width = size * 0.8
        tail_height = size * 0.6
        
        glBegin(GL_TRIANGLES)
        # Vertical stabilizer
        glVertex3f(-size*1.5, 0, 0)
        glVertex3f(-size*1.8, tail_height, 0)
        glVertex3f(-size*1.2, 0, 0)
        
        # Horizontal stabilizers
        glVertex3f(-size*1.5, tail_height*0.5, -tail_width/2)
        glVertex3f(-size*1.8, tail_height*0.5, 0)
        glVertex3f(-size*1.5, tail_height*0.5, tail_width/2)
        glEnd()
