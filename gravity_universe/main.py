import tkinter as tk
from tkinter import messagebox
import random
import math

from gravity_universe.config import WIDTH, HEIGHT, FOV
from gravity_universe.core import NBodyEngine, handle_collisions
from gravity_universe.graphics import SceneRenderer3D
from gravity_universe.gui import ControlPanel, MetricsFrame

class GravityUniverseApp:
    def __init__(self, root):
        self.root = root
        self.root.title("ORBITAL LABS: 3D SPACE-TIME SIMULATOR")
        self.root.geometry(f"{WIDTH + 340}x{HEIGHT}")
        self.root.configure(bg="#050510")
        
        # 1. Initialize core engines
        self.engine = NBodyEngine()
        
        # 2. Main GUI Layout Frames
        self.left_sidebar = tk.Frame(self.root, bg="#050510", padx=15, pady=15, width=340)
        self.left_sidebar.pack(side=tk.LEFT, fill=tk.Y)
        self.left_sidebar.pack_propagate(False)
        
        self.viewport_frame = tk.Frame(self.root, bg="#050510")
        self.viewport_frame.pack(side=tk.RIGHT, expand=True, fill=tk.BOTH)
        
        # 3. Canvas for 3D Projection Rendering
        self.canvas = tk.Canvas(
            self.viewport_frame, width=WIDTH, height=HEIGHT,
            bg="#05050a", highlightthickness=0, bd=0
        )
        self.canvas.pack(expand=True, fill=tk.BOTH)
        
        # 4. Custom Renderer and Camera init
        self.renderer3d = SceneRenderer3D(self.canvas, WIDTH, HEIGHT, fov=FOV)
        
        # 5. UI Widgets (sidebar)
        self.metrics_panel = MetricsFrame(
            self.left_sidebar,
            engine=self.engine,
            on_camera_track_toggle=self.handle_camera_track_toggle,
            on_destroy_body=self.handle_destroy_body
        )
        
        self.control_panel = ControlPanel(
            self.left_sidebar,
            engine=self.engine,
            renderer=self.renderer3d,
            on_preset_load=self.handle_preset_load,
            on_launch_probe=self.handle_launch_probe
        )
        self.control_panel.pack(fill=tk.BOTH, expand=True)
        
        # 6. Camera Angles
        self.pitch = 0.4
        self.yaw = 0.5
        self.roll = 0.0
        
        # Cinematic auto-rotation
        self.auto_rotate = True
        self.last_mouse_x = 0
        self.last_mouse_y = 0
        
        # 7. Visceral Game Screen Shake Variables
        self.screen_shake_ticks = 0
        self.shake_offset_x = 0.0
        self.shake_offset_y = 0.0
        
        # 8. Bind interactive mouse gestures
        self.bind_gestures()
        
        # Start core loop
        self.run_loop()

    def bind_gestures(self):
        # Click Canvas: Select planet
        self.canvas.bind("<Button-1>", self.on_left_click_down)
        self.canvas.bind("<B1-Motion>", self.on_left_click_drag)
        
        # Drag Right Click: Pan Camera Offset
        self.canvas.bind("<Button-3>", self.on_right_click_down)
        self.canvas.bind("<B3-Motion>", self.on_right_click_drag)
        
        # Mouse wheel: Zoom
        self.canvas.bind("<MouseWheel>", self.on_mouse_wheel)
        self.canvas.bind("<Button-4>", lambda e: self.adjust_zoom_delta(1.1))
        self.canvas.bind("<Button-5>", lambda e: self.adjust_zoom_delta(0.9))

    def on_left_click_down(self, event):
        self.auto_rotate = False
        self.last_mouse_x = event.x
        self.last_mouse_y = event.y
        
        # Lock target inspection on click selection
        self.check_viewport_selection(event.x, event.y)

    def on_left_click_drag(self, event):
        dx = event.x - self.last_mouse_x
        dy = event.y - self.last_mouse_y
        
        self.yaw += dx * 0.007
        self.pitch -= dy * 0.007
        
        self.last_mouse_x = event.x
        self.last_mouse_y = event.y

    def on_right_click_down(self, event):
        self.last_mouse_x = event.x
        self.last_mouse_y = event.y

    def on_right_click_drag(self, event):
        dx = event.x - self.last_mouse_x
        dy = event.y - self.last_mouse_y
        
        # Apply panning translations
        self.renderer3d.camera.x_offset += dx
        self.renderer3d.camera.y_offset += dy
        
        self.last_mouse_x = event.x
        self.last_mouse_y = event.y

    def on_mouse_wheel(self, event):
        if event.delta > 0:
            self.adjust_zoom_delta(1.1)
        else:
            self.adjust_zoom_delta(0.9)

    def adjust_zoom_delta(self, factor):
        new_zoom = self.renderer3d.camera.zoom * factor
        self.renderer3d.camera.zoom = max(0.1, min(4.0, new_zoom))
        self.control_panel.scl_time.set(self.control_panel.scl_time.get()) # refresh layout

    def check_viewport_selection(self, click_x, click_y):
        """Projects 3D planet positions to find closest click target, initiating Hud Inspector."""
        bodies = self.engine.bodies
        closest_body = None
        min_click_dist = 25.0 # Max click bounds
        
        # Camera Target Tracking subtraction
        t_offset_x, t_offset_y, t_offset_z = 0.0, 0.0, 0.0
        if self.engine.follow_body:
            t_offset_x = self.engine.follow_body.pos.x
            t_offset_y = self.engine.follow_body.pos.y
            t_offset_z = self.engine.follow_body.pos.z
            
        for b in bodies:
            bx = b.pos.x - t_offset_x
            by = b.pos.y - t_offset_y
            bz = b.pos.z - t_offset_z
            
            pt2d, d = self.renderer3d.camera.transform_and_project(bx, by, bz, self.pitch, self.yaw, self.roll)
            if pt2d:
                dx = click_x - pt2d[0]
                dy = click_y - pt2d[1]
                click_dist = math.sqrt(dx**2 + dy**2)
                
                scale = (self.renderer3d.camera.fov * self.renderer3d.camera.zoom) / d
                sr = b.radius * scale
                
                # Check within click bounds
                if click_dist <= max(sr + 8.0, 15.0) and click_dist < min_click_dist:
                    min_click_dist = click_dist
                    closest_body = b
                    
        if closest_body:
            self.engine.selected_body = closest_body
        else:
            # Clear selection if clicked in empty space
            self.engine.selected_body = None

    def reset_camera(self):
        """Resets camera translations and zoom factors to default."""
        self.renderer3d.camera.x_offset = 0.0
        self.renderer3d.camera.y_offset = 0.0
        self.renderer3d.camera.zoom = 1.0

    def handle_camera_track_toggle(self):
        """Locks or unlocks camera translation track onto selected target."""
        if self.engine.selected_body:
            if self.engine.follow_body == self.engine.selected_body:
                self.engine.follow_body = None
            else:
                self.engine.follow_body = self.engine.selected_body
                self.reset_camera()

    def handle_destroy_body(self):
        """Vaporizes the active inspected planet."""
        if self.engine.selected_body:
            if self.engine.follow_body == self.engine.selected_body:
                self.engine.follow_body = None
            self.engine.bodies = [b for b in self.engine.bodies if b != self.engine.selected_body]
            self.engine.selected_body = None
            self.screen_shake_ticks = 10 # Vaporize visual shake!

    def handle_preset_load(self, name):
        self.engine.load_preset_scenario(name)
        self.reset_camera()
        self.auto_rotate = True

    def handle_launch_probe(self, px, py, pz, vx, vy, vz):
        self.engine.trigger_orbital_launch(px, py, pz, vx, vy, vz)
        self.auto_rotate = False # Follow closely

    def run_loop(self):
        # 1. Physics ODE Update
        if not self.control_panel.is_paused:
            # Integrate using Time speed multiplier
            mult = self.control_panel.time_multiplier
            self.engine.update_physics_rk4(multiplier=mult)
            
            # Check collisions & trigger shake if true
            did_collide = handle_collisions(self.engine)
            if did_collide:
                self.screen_shake_ticks = 18

        # 2. Cinematic slow auto-rotation (if idle)
        if self.auto_rotate:
            self.yaw += 0.002
            
        # 3. Visceral Game Screen Shake Calculations
        if self.screen_shake_ticks > 0:
            # Decelerating screen shake
            intensity = self.screen_shake_ticks * 0.7
            self.shake_offset_x = random.uniform(-intensity, intensity)
            self.shake_offset_y = random.uniform(-intensity, intensity)
            self.screen_shake_ticks -= 1
            
            # Inject shake offsets into camera offsets temporarily
            self.renderer3d.camera.x_offset += self.shake_offset_x
            self.renderer3d.camera.y_offset += self.shake_offset_y
        else:
            self.shake_offset_x = 0.0
            self.shake_offset_y = 0.0

        # 4. Render Step
        self.renderer3d.render(self.engine, self.pitch, self.yaw, self.roll)
        
        # Undo temporary shake offset so camera coordinates don't drift permanently
        if self.shake_offset_x != 0.0 or self.shake_offset_y != 0.0:
            self.renderer3d.camera.x_offset -= self.shake_offset_x
            self.renderer3d.camera.y_offset -= self.shake_offset_y

        # 5. UI Metrics inspector updates
        self.metrics_panel.update_metrics(self.engine)
        
        # Cycle loop at 60fps
        self.root.after(16, self.run_loop)

if __name__ == "__main__":
    root = tk.Tk()
    app = GravityUniverseApp(root)
    root.mainloop()
