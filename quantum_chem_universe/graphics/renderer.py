import math
import tkinter as tk
from quantum_chem_universe.graphics.camera import Camera3D
from quantum_chem_universe.graphics.primitives import PointCloud

class SceneRenderer3D:
    def __init__(self, canvas: tk.Canvas, width, height, fov=600):
        self.canvas = canvas
        self.width = int(width)
        self.height = int(height)
        self.camera = Camera3D(width, height, fov)
        
        # Color palettes
        self.bg_color = (5, 5, 10)  # matching #05050a
        self.pos_phase_color = "#00e5ff" # glowing neon cyan
        self.neg_phase_color = "#ff4081" # glowing hot pink

    def clear_viewport(self):
        self.canvas.delete("all")

    def hex_to_rgb(self, hex_str):
        hex_str = hex_str.lstrip('#')
        if len(hex_str) == 3:
            hex_str = "".join([c*2 for c in hex_str])
        return tuple(int(hex_str[i:i+2], 16) for i in (0, 2, 4))

    def rgb_to_hex(self, rgb):
        return f"#{rgb[0]:02x}{rgb[1]:02x}{rgb[2]:02x}"

    def fade_color(self, hex_color, fraction):
        """Fades a phase color toward the dark background based on wave probability density."""
        try:
            c_rgb = self.hex_to_rgb(hex_color)
            r = int(c_rgb[0] * fraction + self.bg_color[0] * (1.0 - fraction))
            g = int(c_rgb[1] * fraction + self.bg_color[1] * (1.0 - fraction))
            b = int(c_rgb[2] * fraction + self.bg_color[2] * (1.0 - fraction))
            return self.rgb_to_hex((max(0, min(255, r)), max(0, min(255, g)), max(0, min(255, b))))
        except Exception:
            return "#333355"

    def render_point_cloud(self, cloud: PointCloud, rx, ry, rz):
        """Renders 3D atomic/molecular point fragments and nuclei using Z-sorted perspective projection."""
        self.clear_viewport()
        
        primitives = [] # list of tuples: (depth, type, data_dict)
        
        # 1. Project all atomic/molecular cloud points
        # To avoid performance lag, we can calculate a probability scale
        max_psi_sq = 1e-10
        for p in cloud.points:
            psi_sq = p.psi ** 2
            if psi_sq > max_psi_sq:
                max_psi_sq = psi_sq

        for p in cloud.points:
            pt2d, d = self.camera.transform_and_project(p.x, p.y, p.z, rx, ry, rz)
            if pt2d:
                # Scale point size slightly based on depth and probability density
                scale = (self.camera.fov * self.camera.zoom) / d
                base_r = 1.0 + (p.psi ** 2 / max_psi_sq) * 1.5
                pr = max(1.0, min(4.5, base_r * scale * 0.12))
                
                # Determine phase color and probability-based fade fraction
                raw_color = self.pos_phase_color if p.phase_sign > 0 else self.neg_phase_color
                prob_frac = max(0.2, min(1.0, (p.psi ** 2 / max_psi_sq) ** 0.25))
                shaded_color = self.fade_color(raw_color, prob_frac)
                
                primitives.append((
                    d,
                    'point',
                    {
                        'pos': pt2d,
                        'radius': pr,
                        'color': shaded_color
                    }
                ))

        # 2. Project all atomic Nuclei
        for nx, ny, nz, name in cloud.nuclei:
            pt2d, d = self.camera.transform_and_project(nx, ny, nz, rx, ry, rz)
            if pt2d:
                scale = (self.camera.fov * self.camera.zoom) / d
                nr = max(6.0, 18.0 * scale * 0.15) # solid size
                
                primitives.append((
                    d - 10.0, # draw nuclei slightly in front of their center point
                    'nucleus',
                    {
                        'pos': pt2d,
                        'radius': nr,
                        'name': name
                    }
                ))

        # 3. Unified Z-sorted Rasterization
        # Sort in descending order of depth (far away drawn first, close drawn on top)
        sorted_primitives = sorted(primitives, key=lambda x: x[0], reverse=True)
        
        for depth, p_type, data in sorted_primitives:
            if p_type == 'point':
                sx, sy = data['pos'][0], data['pos'][1]
                sr = data['radius']
                self.canvas.create_oval(
                    sx - sr, sy - sr, sx + sr, sy + sr,
                    fill=data['color'],
                    outline=""
                )
            elif p_type == 'nucleus':
                sx, sy = data['pos'][0], data['pos'][1]
                sr = data['radius']
                
                # Solid white nuclear sphere with golden outline
                self.canvas.create_oval(
                    sx - sr, sy - sr, sx + sr, sy + sr,
                    fill="#ffffff",
                    outline="#ffcc00",
                    width=2
                )
                
                # Nucleus identification label
                self.canvas.create_text(
                    sx, sy,
                    text=data['name'],
                    fill="#151525",
                    font=("Consolas", int(sr*0.8), "bold")
                )
