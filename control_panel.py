"""
Wind and Environment Control Panel
Real-time adjustment of environmental parameters
"""

import tkinter as tk
from tkinter import ttk
import threading


class ControlPanel:
    """GUI control panel for physics parameters"""
    
    def __init__(self, physics_engine):
        self.physics = physics_engine
        self.window = None
        self.running = False
        
    def start(self):
        """Start control panel in separate thread"""
        self.running = True
        thread = threading.Thread(target=self._run_gui, daemon=True)
        thread.start()
    
    def _run_gui(self):
        """Create and run GUI"""
        self.window = tk.Tk()
        self.window.title("Flight Simulator Controls")
        self.window.geometry("400x500")
        self.window.configure(bg='#2b2b2b')
        
        style = ttk.Style()
        style.theme_use('clam')
        
        # Title
        title = tk.Label(self.window, text="Aerodynamics Control Panel", 
                        font=("Arial", 16, "bold"), bg='#2b2b2b', fg='#00ff00')
        title.pack(pady=10)
        
        # Wind Controls
        wind_frame = tk.LabelFrame(self.window, text="Wind Conditions", 
                                   font=("Arial", 12, "bold"),
                                   bg='#2b2b2b', fg='#00aaff', bd=2)
        wind_frame.pack(padx=20, pady=10, fill='x')
        
        # Wind X
        self._create_slider(wind_frame, "Wind X (m/s):", -20, 20, 
                           lambda v: setattr(self.physics, 'wind_x', v))
        
        # Wind Y
        self._create_slider(wind_frame, "Wind Y (m/s):", -20, 20,
                           lambda v: setattr(self.physics, 'wind_y', v))
        
        # Wind Z
        self._create_slider(wind_frame, "Wind Z (m/s):", -20, 20,
                           lambda v: setattr(self.physics, 'wind_z', v))
        
        # Object Properties
        prop_frame = tk.LabelFrame(self.window, text="Object Properties",
                                   font=("Arial", 12, "bold"),
                                   bg='#2b2b2b', fg='#00aaff', bd=2)
        prop_frame.pack(padx=20, pady=10, fill='x')
        
        # Mass
        self._create_slider(prop_frame, "Mass (kg):", 0.5, 10,
                           lambda v: setattr(self.physics, 'mass', v),
                           initial=self.physics.mass)
        
        # Air Density
        env_frame = tk.LabelFrame(self.window, text="Environment",
                                  font=("Arial", 12, "bold"),
                                  bg='#2b2b2b', fg='#00aaff', bd=2)
        env_frame.pack(padx=20, pady=10, fill='x')
        
        # Air Density
        self._create_slider(env_frame, "Air Density (kg/m³):", 0.5, 2.0,
                           lambda v: setattr(self.physics, 'air_density', v),
                           initial=self.physics.air_density, resolution=0.01)
        
        # Gravity
        self._create_slider(env_frame, "Gravity (m/s²):", 0, 20,
                           lambda v: setattr(self.physics, 'gravity', v),
                           initial=self.physics.gravity, resolution=0.1)
        
        # Reset Button
        reset_btn = tk.Button(self.window, text="RESET ALL", 
                             command=self._reset_defaults,
                             bg='#ff4444', fg='white', 
                             font=("Arial", 12, "bold"),
                             activebackground='#cc0000')
        reset_btn.pack(pady=20)
        
        # Info Label
        info = tk.Label(self.window, 
                       text="Adjust parameters in real-time",
                       font=("Arial", 9), bg='#2b2b2b', fg='#888888')
        info.pack(pady=5)
        
        self.window.mainloop()
    
    def _create_slider(self, parent, label, min_val, max_val, callback, 
                      initial=0, resolution=0.1):
        """Create a labeled slider"""
        frame = tk.Frame(parent, bg='#2b2b2b')
        frame.pack(padx=10, pady=5, fill='x')
        
        lbl = tk.Label(frame, text=label, bg='#2b2b2b', fg='#ffffff',
                      font=("Arial", 10), width=20, anchor='w')
        lbl.pack(side='left')
        
        var = tk.DoubleVar(value=initial)
        value_lbl = tk.Label(frame, textvariable=var, bg='#2b2b2b', 
                            fg='#00ff00', font=("Arial", 10, "bold"), width=8)
        value_lbl.pack(side='right')
        
        def on_change(val):
            value = float(val)
            var.set(round(value, 2))
            callback(value)
        
        slider = tk.Scale(frame, from_=min_val, to=max_val, 
                         orient='horizontal', resolution=resolution,
                         command=on_change, bg='#3b3b3b', fg='#ffffff',
                         troughcolor='#1b1b1b', highlightthickness=0,
                         length=150)
        slider.set(initial)
        slider.pack(side='right', padx=5)
    
    def _reset_defaults(self):
        """Reset all values to defaults"""
        import config
        self.physics.wind_x = config.WIND_X
        self.physics.wind_y = config.WIND_Y
        self.physics.wind_z = config.WIND_Z
        self.physics.mass = config.OBJECT_MASS
        self.physics.air_density = config.AIR_DENSITY
        self.physics.gravity = config.GRAVITY
        print("✓ Reset to default values")
    
    def stop(self):
        """Stop the control panel"""
        self.running = False
        if self.window:
            self.window.quit()
