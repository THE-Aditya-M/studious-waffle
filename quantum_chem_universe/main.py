import tkinter as tk
from tkinter import ttk
import random
import math

from quantum_chem_universe.config import WIDTH, HEIGHT, FOV
from quantum_chem_universe.core import solve_atomic_orbital, solve_molecular_orbital
from quantum_chem_universe.graphics import SceneRenderer3D, PointCloud
from quantum_chem_universe.gui import ViewManager, AtomPanel, MoleculePanel, QuantumMetrics

class QuantumChemUniverseApp:
    def __init__(self, root):
        self.root = root
        self.root.title("QUANTUM CHEM LAB: 3D SCHRÖDINGER ORBITAL SIMULATOR")
        self.root.geometry(f"{WIDTH + 340}x{HEIGHT}")
        self.root.configure(bg="#050510")
        
        # Style layout for Ttk options
        style = ttk.Style()
        style.theme_use("clam")
        style.configure(".", bg="#050510", fg="#ffffff")
        
        # 1. Main visual viewport layout
        self.left_sidebar = tk.Frame(self.root, bg="#050510", padx=15, pady=15, width=340)
        self.left_sidebar.pack(side=tk.LEFT, fill=tk.Y)
        self.left_sidebar.pack_propagate(False)
        
        self.viewport_frame = tk.Frame(self.root, bg="#050510")
        self.viewport_frame.pack(side=tk.RIGHT, expand=True, fill=tk.BOTH)
        
        # 2. Canvas for point fragments rasterization
        self.canvas = tk.Canvas(
            self.viewport_frame, width=WIDTH, height=HEIGHT,
            bg="#05050a", highlightthickness=0, bd=0
        )
        self.canvas.pack(expand=True, fill=tk.BOTH)
        
        # 3. 3D projection camera and renderer
        self.renderer3d = SceneRenderer3D(self.canvas, WIDTH, HEIGHT, fov=FOV)
        
        # 4. Initialize sidebar HUD panels
        self.init_mode_toggles()
        
        # Metrics scoreboard
        self.metrics_panel = QuantumMetrics(self.left_sidebar)
        
        # Scrollable container for parameters form
        self.params_container = tk.Frame(self.left_sidebar, bg="#050510")
        self.params_container.pack(fill=tk.BOTH, expand=True)
        
        # Atom parameters subpanel
        self.atom_panel = AtomPanel(self.params_container, on_params_change=self.handle_atom_params_change)
        
        # Molecule parameters subpanel
        self.molecule_panel = MoleculePanel(self.params_container, on_molecule_params_change=self.handle_molecule_params_change)
        
        # ViewManager state switcher
        self.view_manager = ViewManager(
            self.params_container,
            self.atom_panel,
            self.molecule_panel,
            on_mode_change_callback=self.handle_mode_change
        )
        
        # 5. Core States
        self.active_cloud = None
        
        # Active Atomic values
        self.atom_n, self.atom_l, self.atom_m = 2, 1, 0
        self.atom_samples = 6000
        
        # Active Molecular values
        self.mol_na, self.mol_la, self.mol_ma = 2, 1, 0
        self.mol_nb, self.mol_lb, self.mol_mb = 2, 1, 0
        self.mol_R = 4.0
        self.mol_is_bonding = True
        
        # Start in Atom Mode
        self.view_manager.switch_to_atom()
        
        # 6. Viewport angles
        self.pitch = 0.4
        self.yaw = 0.6
        self.roll = 0.0
        
        self.auto_rotate = True
        self.last_mouse_x = 0
        self.last_mouse_y = 0
        
        # Bind interactive mouse dragging
        self.bind_gestures()
        
        # Start loop
        self.run_loop()

    def init_mode_toggles(self):
        """Creates top state-switcher buttons in the HUD sidebar."""
        frame = tk.LabelFrame(
            self.left_sidebar, text="QUANTUM MATRIX MODE SELECT", bg="#0b0b16", fg="#00e5ff",
            font=("Consolas", 9, "bold"), padx=8, pady=8, relief=tk.FLAT, bd=1
        )
        frame.pack(fill=tk.X, pady=(0, 10))
        
        self.btn_atom_mode = tk.Button(
            frame, text="SINGLE ATOM DENSITY", command=lambda: self.view_manager.switch_to_atom(),
            bg="#112c3f", fg="#00e5ff", font=("Consolas", 8, "bold"), relief=tk.FLAT, activebackground="#1a3f5a"
        )
        self.btn_atom_mode.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=2)
        
        self.btn_molecule_mode = tk.Button(
            frame, text="MOLECULAR OVERLAYS", command=lambda: self.view_manager.switch_to_molecule(),
            bg="#151525", fg="#a5a5b5", font=("Consolas", 8, "bold"), relief=tk.FLAT, activebackground="#1e1e35"
        )
        self.btn_molecule_mode.pack(side=tk.RIGHT, fill=tk.X, expand=True, padx=2)

    def bind_gestures(self):
        # Click & Drag: Rotate Camera
        self.canvas.bind("<Button-1>", self.on_left_click_down)
        self.canvas.bind("<B1-Motion>", self.on_left_click_drag)
        
        # Click & Drag Right: Pan Camera X/Y
        self.canvas.bind("<Button-3>", self.on_right_click_down)
        self.canvas.bind("<B3-Motion>", self.on_right_click_drag)
        
        # Scroll: Zoom Camera
        self.canvas.bind("<MouseWheel>", self.on_mouse_wheel)
        self.canvas.bind("<Button-4>", lambda e: self.adjust_zoom_delta(1.1))
        self.canvas.bind("<Button-5>", lambda e: self.adjust_zoom_delta(0.9))

    def on_left_click_down(self, event):
        self.auto_rotate = False
        self.last_mouse_x = event.x
        self.last_mouse_y = event.y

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

    def handle_mode_change(self, mode):
        """Triggers updates on sidebar tabs buttons styling when view flips."""
        if mode == "Atom":
            self.btn_atom_mode.config(bg="#112c3f", fg="#00e5ff")
            self.btn_molecule_mode.config(bg="#151525", fg="#a5a5b5")
            self.regenerate_atomic_cloud()
        else: # Molecule
            self.btn_atom_mode.config(bg="#151525", fg="#a5a5b5")
            self.btn_molecule_mode.config(bg="#3a1e42", fg="#ff4081")
            self.regenerate_molecular_cloud()

    def handle_atom_params_change(self, n, l, m, samples):
        self.atom_n = n
        self.atom_l = l
        self.atom_m = m
        self.atom_samples = samples
        self.regenerate_atomic_cloud()

    def handle_molecule_params_change(self, na, la, ma, nb, lb, mb, R, is_bonding):
        self.mol_na = na
        self.mol_la = la
        self.mol_ma = ma
        self.mol_nb = nb
        self.mol_lb = lb
        self.mol_mb = mb
        self.mol_R = R
        self.mol_is_bonding = is_bonding
        self.regenerate_molecular_cloud()

    def regenerate_atomic_cloud(self):
        """Invokes Monte Carlo sampler to rebuild PointCloud for active quantum numbers."""
        raw_points = solve_atomic_orbital(self.atom_n, self.atom_l, self.atom_m, self.atom_samples)
        
        # Single central nucleus at (0, 0, 0)
        nuclei = [(0.0, 0.0, 0.0, "H")]
        self.active_cloud = PointCloud(raw_points, nuclei)
        
        # Update metrics board
        self.metrics_panel.update_metrics_atom(self.atom_n, self.atom_l, self.atom_m)

    def regenerate_molecular_cloud(self):
        """Invokes LCAO superposition matrix solvers to rebuild PointCloud."""
        raw_points = solve_molecular_orbital(
            self.mol_na, self.mol_la, self.mol_ma,
            self.mol_nb, self.mol_lb, self.mol_mb,
            self.mol_R, self.mol_is_bonding, sample_size=7000
        )
        
        # Two nuclei separated on X-axis: A (-R/2, 0, 0) and B (R/2, 0, 0)
        nuclei = [
            (-self.mol_R / 2.0, 0.0, 0.0, "A"),
            (self.mol_R / 2.0, 0.0, 0.0, "B")
        ]
        self.active_cloud = PointCloud(raw_points, nuclei)
        
        # Update metrics board
        self.metrics_panel.update_metrics_molecule(
            self.mol_na, self.mol_la, self.mol_ma,
            self.mol_nb, self.mol_lb, self.mol_mb,
            self.mol_is_bonding
        )

    def run_loop(self):
        # 1. Idle auto-rotation
        if self.auto_rotate:
            self.yaw += 0.003
            
        # 2. Render Point Cloud Step
        if self.active_cloud:
            self.renderer3d.render_point_cloud(
                self.active_cloud,
                self.pitch,
                self.yaw,
                self.roll
            )
            
        # Recycle loop at 45fps (calibrated for point cloud render budgets)
        self.root.after(22, self.run_loop)

if __name__ == "__main__":
    root = tk.Tk()
    app = QuantumChemUniverseApp(root)
    root.mainloop()
