import math
import tkinter as tk
from gravity_universe.graphics.camera import Camera3D
from gravity_universe.graphics.structures import generate_spacetime_grid_mesh

class SceneRenderer3D:
    def __init__(self, canvas: tk.Canvas, width, height, fov=600):
        self.canvas = canvas
        self.width = int(width)
        self.height = int(height)
        self.camera = Camera3D(width, height, fov)
        
        # Display settings (toggled via HUD controls)
        self.show_grid = True
        self.show_vectors = True
        self.show_predictions = True
        self.show_corona = True
        
        self.bg_color = (5, 5, 10)  # matching canvas background #05050a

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
        """Linearly interpolates a hex color toward the dark background color."""
        try:
            c_rgb = self.hex_to_rgb(hex_color)
            r = int(c_rgb[0] * fraction + self.bg_color[0] * (1.0 - fraction))
            g = int(c_rgb[1] * fraction + self.bg_color[1] * (1.0 - fraction))
            b = int(c_rgb[2] * fraction + self.bg_color[2] * (1.0 - fraction))
            return self.rgb_to_hex((max(0, min(255, r)), max(0, min(255, g)), max(0, min(255, b))))
        except Exception:
            return "#2a2a40"

    def render(self, engine, rx, ry, rz):
        self.clear_viewport()
        
        bodies = engine.bodies
        primitives = []
        
        # Camera Target Tracking: Center the camera on the followed body
        t_offset_x, t_offset_y, t_offset_z = 0.0, 0.0, 0.0
        if engine.follow_body:
            t_offset_x = engine.follow_body.pos.x
            t_offset_y = engine.follow_body.pos.y
            t_offset_z = engine.follow_body.pos.z
            
        # Helper to subtract camera track offset
        def adjust_coords(pos_vec):
            return pos_vec.x - t_offset_x, pos_vec.y - t_offset_y, pos_vec.z - t_offset_z

        # ==========================================
        # 1. OPTIONAL: GENERAL RELATIVITY SPACETIME GRID
        # ==========================================
        if self.show_grid:
            grid_mesh = generate_spacetime_grid_mesh(bodies, subdivisions=14, spacing=55.0)
            
            # Project grid vertices
            screen_points = []
            depth_points = []
            
            for v in grid_mesh.vertices:
                # Track camera follow offset
                vx = v.x - t_offset_x
                vy = v.y - t_offset_y
                vz = v.z - t_offset_z
                
                pt2d, d = self.camera.transform_and_project(vx, vy, vz, rx, ry, rz)
                screen_points.append(pt2d)
                depth_points.append(d)
                
            # Connect grid lines
            for edge in grid_mesh.edges:
                p1, p2 = screen_points[edge[0]], screen_points[edge[1]]
                d1, d2 = depth_points[edge[0]], depth_points[edge[1]]
                if p1 and p2:
                    avg_d = (d1 + d2) * 0.5
                    primitives.append((
                        avg_d,
                        'grid_line',
                        {
                            'p1': p1,
                            'p2': p2,
                            'color': "#16162d" # Deep glowing grid color
                        }
                    ))

        # ==========================================
        # 2. RENDER PLANET HISTORICAL TRAILS
        # ==========================================
        for b in bodies:
            if len(b.trail) > 1:
                n_points = len(b.trail)
                for k in range(n_points - 1):
                    # Adjust historical coordinates for follow offset
                    p1_adjusted = (b.trail[k][0] - t_offset_x, b.trail[k][1] - t_offset_y, b.trail[k][2] - t_offset_z)
                    p2_adjusted = (b.trail[k+1][0] - t_offset_x, b.trail[k+1][1] - t_offset_y, b.trail[k+1][2] - t_offset_z)
                    
                    pt1_2d, d1 = self.camera.transform_and_project(p1_adjusted[0], p1_adjusted[1], p1_adjusted[2], rx, ry, rz)
                    pt2_2d, d2 = self.camera.transform_and_project(p2_adjusted[0], p2_adjusted[1], p2_adjusted[2], rx, ry, rz)
                    
                    if pt1_2d and pt2_2d:
                        avg_d = (d1 + d2) * 0.5
                        fraction = (k + 1) / n_points
                        trail_color = self.fade_color(b.color, fraction * 0.55)
                        
                        primitives.append((
                            avg_d,
                            'line',
                            {
                                'p1': pt1_2d,
                                'p2': pt2_2d,
                                'color': trail_color,
                                'width': 1,
                                'dash': None
                            }
                        ))

        # ==========================================
        # 3. OPTIONAL: ORBITAL TRAJECTORY PREDICTIONS
        # ==========================================
        if self.show_predictions:
            forecasts = engine.predict_future_trajectories()
            for bid, points in forecasts.items():
                # Find corresponding body to match color
                body = next((b for b in bodies if b.id == bid), None)
                if body and len(points) > 1:
                    for k in range(0, len(points) - 1, 2): # Draw dashed trajectory lines
                        p1_3d = points[k]
                        p2_3d = points[k+1]
                        
                        p1_adj = (p1_3d[0] - t_offset_x, p1_3d[1] - t_offset_y, p1_3d[2] - t_offset_z)
                        p2_adj = (p2_3d[0] - t_offset_x, p2_3d[1] - t_offset_y, p2_3d[2] - t_offset_z)
                        
                        pt1_2d, d1 = self.camera.transform_and_project(p1_adj[0], p1_adj[1], p1_adj[2], rx, ry, rz)
                        pt2_2d, d2 = self.camera.transform_and_project(p2_adj[0], p2_adj[1], p2_adj[2], rx, ry, rz)
                        
                        if pt1_2d and pt2_2d:
                            avg_d = (d1 + d2) * 0.5
                            # Glow forecasting color (slightly tinted cyan/green or body color)
                            pred_color = self.fade_color(body.color, 0.4)
                            primitives.append((
                                avg_d,
                                'line',
                                {
                                    'p1': pt1_2d,
                                    'p2': pt2_2d,
                                    'color': pred_color,
                                    'width': 1,
                                    'dash': (2, 4)
                                }
                            ))

        # ==========================================
        # 4. OPTIONAL: TACTICAL VECTORS (VELOCITY & ACCEL)
        # ==========================================
        if self.show_vectors:
            # Precalculate accelerations for acceleration vectors
            pos_dict = {b.id: b.pos for b in bodies}
            accels = engine.get_acceleration(pos_dict)
            
            for b in bodies:
                bx, by, bz = adjust_coords(b.pos)
                pt_start, d_start = self.camera.transform_and_project(bx, by, bz, rx, ry, rz)
                
                if pt_start:
                    # 1. Velocity vector (green arrow)
                    v_mag = b.vel.length()
                    if v_mag > 0.05:
                        v_scaled = b.vel.normalize() * (v_mag * 6.0 + 15.0)
                        pt_end, d_end = self.camera.transform_and_project(bx + v_scaled.x, by + v_scaled.y, bz + v_scaled.z, rx, ry, rz)
                        if pt_end:
                            avg_d = (d_start + d_end) * 0.5
                            primitives.append((
                                avg_d - 2.0, # draw slightly in front
                                'vector',
                                {
                                    'p1': pt_start,
                                    'p2': pt_end,
                                    'color': "#00ff66",  # Emerald vector
                                    'label': f"{v_mag:.1f} km/s" if b == engine.selected_body else ""
                                }
                            ))
                            
                    # 2. Acceleration Vector (red force arrow)
                    a_vec = accels.get(b.id, None)
                    if a_vec and a_vec.length() > 0.01:
                        a_mag = a_vec.length()
                        # Scale acceleration force vector
                        a_scaled = a_vec.normalize() * (a_mag * 350.0 + 15.0)
                        pt_end_a, d_end_a = self.camera.transform_and_project(bx + a_scaled.x, by + a_scaled.y, bz + a_scaled.z, rx, ry, rz)
                        if pt_end_a:
                            avg_d = (d_start + d_end_a) * 0.5
                            primitives.append((
                                avg_d - 2.0,
                                'vector',
                                {
                                    'p1': pt_start,
                                    'p2': pt_end_a,
                                    'color': "#ff3333",  # Crimson vector
                                    'label': f"{a_mag:.2f} G" if b == engine.selected_body else ""
                                }
                            ))

        # ==========================================
        # 5. PLANET/STAR CORE SPHERES & LABELS
        # ==========================================
        for b in bodies:
            bx, by, bz = adjust_coords(b.pos)
            pt2d, d = self.camera.transform_and_project(bx, by, bz, rx, ry, rz)
            
            if pt2d:
                scale = (self.camera.fov * self.camera.zoom) / d
                sr = max(1.5, b.radius * scale)
                
                # Stellar Corona Atmospheres (Orange/Yellow halo)
                is_star = (b.radius > 20.0)
                if self.show_corona and is_star:
                    primitives.append((
                        d + 5.0, # draw halo slightly behind core
                        'corona',
                        {
                            'pos': pt2d,
                            'radius': sr * 1.4,
                            'color': "#ff7700"
                        }
                    ))
                    primitives.append((
                        d + 2.0,
                        'corona',
                        {
                            'pos': pt2d,
                            'radius': sr * 1.2,
                            'color': "#ffaa00"
                        }
                    ))
                
                # Core Sphere
                primitives.append((
                    d,
                    'body',
                    {
                        'id': b.id,
                        'pos': pt2d,
                        'radius': sr,
                        'color': b.color,
                        'name': b.name,
                        'mass': b.mass,
                        'is_selected': (b == engine.selected_body),
                        'is_probe': b.is_probe
                    }
                ))

        # ==========================================
        # 6. unified Z-SORTED DRAWING
        # ==========================================
        sorted_primitives = sorted(primitives, key=lambda p: p[0], reverse=True)
        
        for depth, p_type, data in sorted_primitives:
            if p_type == 'grid_line':
                self.canvas.create_line(
                    data['p1'][0], data['p1'][1],
                    data['p2'][0], data['p2'][1],
                    fill=data['color'],
                    width=1
                )
                
            elif p_type == 'line':
                self.canvas.create_line(
                    data['p1'][0], data['p1'][1],
                    data['p2'][0], data['p2'][1],
                    fill=data['color'],
                    width=data['width'],
                    dash=data['dash']
                )
                
            elif p_type == 'vector':
                # Draw vector visualizer arrow
                x1, y1 = data['p1'][0], data['p1'][1]
                x2, y2 = data['p2'][0], data['p2'][1]
                self.canvas.create_line(
                    x1, y1, x2, y2,
                    fill=data['color'],
                    width=2,
                    arrow=tk.LAST,
                    arrowshape=(8, 10, 3)
                )
                if data['label']:
                    self.canvas.create_text(
                        x2, y2 - 8,
                        text=data['label'],
                        fill=data['color'],
                        font=("Consolas", 7, "bold")
                    )
                    
            elif p_type == 'corona':
                # Semi-transparent corona halo rings
                sx, sy = data['pos'][0], data['pos'][1]
                cr = data['radius']
                self.canvas.create_oval(
                    sx - cr, sy - cr, sx + cr, sy + cr,
                    fill="",
                    outline=data['color'],
                    width=1
                )
                
            elif p_type == 'body':
                sx, sy = data['pos'][0], data['pos'][1]
                sr = data['radius']
                color = data['color']
                
                # Render shaded sphere
                self.canvas.create_oval(
                    sx - sr, sy - sr, sx + sr, sy + sr,
                    fill=color,
                    outline=self.fade_color(color, 0.6),
                    width=1
                )
                
                # Glossy highlight flare
                if sr > 4.0:
                    fr = sr * 0.45
                    self.canvas.create_oval(
                        sx - sr*0.4, sy - sr*0.4, sx - sr*0.4 + fr, sy - sr*0.4 + fr,
                        fill="#ffffff",
                        outline="",
                        stipple="gray25" if hasattr(self.canvas, "stipple") else None
                    )
                
                # Target HUD selection reticle brackets
                if data['is_selected']:
                    br = sr + 6.0
                    col_hud = "#00ffff" if not data['is_probe'] else "#ff00ff"
                    # Top-left corner bracket
                    self.canvas.create_line(sx - br, sy - br + 5, sx - br, sy - br, fill=col_hud, width=2)
                    self.canvas.create_line(sx - br, sy - br, sx - br + 5, sy - br, fill=col_hud, width=2)
                    # Top-right
                    self.canvas.create_line(sx + br, sy - br + 5, sx + br, sy - br, fill=col_hud, width=2)
                    self.canvas.create_line(sx + br, sy - br, sx + br - 5, sy - br, fill=col_hud, width=2)
                    # Bottom-left
                    self.canvas.create_line(sx - br, sy + br - 5, sx - br, sy + br, fill=col_hud, width=2)
                    self.canvas.create_line(sx - br, sy + br, sx - br + 5, sy + br, fill=col_hud, width=2)
                    # Bottom-right
                    self.canvas.create_line(sx + br, sy + br - 5, sx + br, sy + br, fill=col_hud, width=2)
                    self.canvas.create_line(sx + br, sy + br, sx + br - 5, sy + br, fill=col_hud, width=2)
                    
                    # Highlight Text ID
                    self.canvas.create_text(
                        sx, sy - sr - 12,
                        text="[TARGET SELECTED]",
                        fill=col_hud,
                        font=("Consolas", 6, "bold")
                    )

                # Body label text
                txt_color = "#ffffff" if data['is_selected'] else "#9999aa"
                self.canvas.create_text(
                    sx, sy + sr + 12,
                    text=f"{data['name']}\nM:{data['mass']:,.0f}",
                    fill=txt_color,
                    font=("Consolas", 7),
                    justify=tk.CENTER
                )
