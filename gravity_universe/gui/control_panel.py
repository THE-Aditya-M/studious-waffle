import tkinter as tk

class ControlPanel(tk.Frame):
    def __init__(self, parent, engine, renderer, on_preset_load, on_launch_probe, **kwargs):
        super().__init__(parent, bg="#050510", padx=10, pady=5, width=320, **kwargs)
        self.engine = engine
        self.renderer = renderer
        self.on_preset_load = on_preset_load
        self.on_launch_probe = on_launch_probe
        
        self.pack(side=tk.LEFT, fill=tk.Y)
        
        # Styles
        self.fg_cyan = "#00e5ff"
        self.fg_pink = "#ff4081"
        self.bg_dark = "#0b0b16"
        self.font_title = ("Consolas", 9, "bold")
        self.font_label = ("Consolas", 8)
        
        # Time warp multipliers state
        self.is_paused = False
        self.time_multiplier = 1.0
        
        # 1. Preset Scenarios HUD
        self.init_presets_panel()
        
        # 2. Game Mode Selector
        self.init_game_mode_panel()
        
        # 3. Dynamic Spawner Panel (Switches between Sandbox & Challenge)
        self.spawner_container = tk.Frame(self, bg="#050510")
        self.spawner_container.pack(fill=tk.X, pady=8)
        self.init_sandbox_spawner()
        self.init_challenge_launcher()
        
        # Show Sandbox spawner by default
        self.show_sandbox_spawner()
        
        # 4. Interactive Display Overlays (Toggles)
        self.init_visual_overlays()
        
        # 5. Simulation Engine / Time Warp Panel
        self.init_time_engine()

    def init_presets_panel(self):
        frame = tk.LabelFrame(
            self, text="LOAD ASTROPHYSICAL PRESETS", bg=self.bg_dark, fg=self.fg_cyan,
            font=self.font_title, padx=8, pady=8, relief=tk.FLAT, bd=1
        )
        frame.pack(fill=tk.X, pady=(0, 8))
        
        # Grid of scenarios
        presets = [
            ("Solar System", "Solar System"),
            ("Binary Stars", "Binary Stars"),
            ("Three-Body Chaos", "Three-Body Chaos"),
            ("Galaxy Clash", "Galaxy Collision")
        ]
        
        btn_style = {"bg": "#151525", "fg": "#ffffff", "font": ("Consolas", 8, "bold"), "relief": tk.FLAT, "pady": 4}
        
        row, col = 0, 0
        for label, name in presets:
            btn = tk.Button(
                frame, text=label, command=lambda n=name: self.on_preset_load(n),
                activebackground="#1e1e35", activeforeground="#ffffff", **btn_style
            )
            btn.grid(row=row, column=col, sticky="ew", padx=2, pady=2)
            frame.grid_columnconfigure(col, weight=1)
            
            col += 1
            if col > 1:
                col = 0
                row += 1

    def init_game_mode_panel(self):
        frame = tk.LabelFrame(
            self, text="SELECT SIMULATION MODE", bg=self.bg_dark, fg=self.fg_cyan,
            font=self.font_title, padx=8, pady=6, relief=tk.FLAT, bd=1
        )
        frame.pack(fill=tk.X, pady=(0, 8))
        
        self.btn_sandbox_mode = tk.Button(
            frame, text="SANDBOX PLAYGROUND", command=self.set_sandbox_mode,
            bg="#112c3f", fg="#00e5ff", font=("Consolas", 8, "bold"), relief=tk.FLAT, activebackground="#1a3f5a"
        )
        self.btn_sandbox_mode.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=2)
        
        self.btn_challenge_mode = tk.Button(
            frame, text="LAUNCH CHALLENGE", command=self.set_challenge_mode,
            bg="#25162a", fg="#ff4081", font=("Consolas", 8, "bold"), relief=tk.FLAT, activebackground="#3a1e42"
        )
        self.btn_challenge_mode.pack(side=tk.RIGHT, fill=tk.X, expand=True, padx=2)

    def init_sandbox_spawner(self):
        self.sandbox_frame = tk.LabelFrame(
            self.spawner_container, text="SANDBOX PLANET SPARK", bg=self.bg_dark, fg=self.fg_cyan,
            font=self.font_title, padx=8, pady=8, relief=tk.FLAT, bd=1
        )
        
        lbl_style = {"bg": self.bg_dark, "fg": "#8a90a6", "font": self.font_label}
        scl_style = {
            "bg": self.bg_dark, "fg": "#ffffff", "troughcolor": "#151525", "bd": 0,
            "highlightthickness": 0, "orient": tk.HORIZONTAL, "font": ("Consolas", 7)
        }
        
        # Size (Radius)
        tk.Label(self.sandbox_frame, text="Radius (r):", **lbl_style).pack(anchor="w")
        self.scl_radius = tk.Scale(self.sandbox_frame, from_=3, to=30, resolution=1, **scl_style)
        self.scl_radius.set(10)
        self.scl_radius.pack(fill=tk.X)
        
        # Position X
        tk.Label(self.sandbox_frame, text="Distance X (px):", **lbl_style).pack(anchor="w", pady=(4, 0))
        self.scl_pos_x = tk.Scale(self.sandbox_frame, from_=-350, to=350, resolution=10, **scl_style)
        self.scl_pos_x.set(180)
        self.scl_pos_x.pack(fill=tk.X)
        
        # Speed Vz (orbital velocity vector)
        tk.Label(self.sandbox_frame, text="Orbit Speed Vz (km/s):", **lbl_style).pack(anchor="w", pady=(4, 0))
        self.scl_speed_z = tk.Scale(self.sandbox_frame, from_=-10.0, to=10.0, resolution=0.5, **scl_style)
        self.scl_speed_z.set(5.5)
        self.scl_speed_z.pack(fill=tk.X)
        
        # Color dropdown selection
        color_row = tk.Frame(self.sandbox_frame, bg=self.bg_dark)
        color_row.pack(fill=tk.X, pady=6)
        tk.Label(color_row, text="Inject Color:", **lbl_style).pack(side=tk.LEFT)
        self.color_var = tk.StringVar(value="#4fc3f7")
        opt_color = tk.OptionMenu(
            color_row, self.color_var,
            "#4fc3f7", "#a5d6a7", "#ff8a65", "#b39ddb", "#fff59d", "#ff80ab"
        )
        opt_color.config(bg="#151525", fg="#ffffff", relief=tk.FLAT, bd=0, font=self.font_label)
        opt_color["menu"].config(bg="#151525", fg="#ffffff", font=self.font_label)
        opt_color.pack(side=tk.RIGHT)
        
        btn_spawn = tk.Button(
            self.sandbox_frame, text="INJECT CELESTIAL BODY", command=self.do_sandbox_spawn,
            bg="#1a73e8", fg="white", font=("Consolas", 8, "bold"), relief=tk.FLAT, activebackground="#2980b9"
        )
        btn_spawn.pack(fill=tk.X, pady=(6, 0))

    def init_challenge_launcher(self):
        self.challenge_frame = tk.LabelFrame(
            self.spawner_container, text="PROBE INSERTION SYSTEMS", bg=self.bg_dark, fg=self.fg_pink,
            font=self.font_title, padx=8, pady=8, relief=tk.FLAT, bd=1
        )
        
        lbl_style = {"bg": self.bg_dark, "fg": "#8a90a6", "font": self.font_label}
        scl_style = {
            "bg": self.bg_dark, "fg": "#ffffff", "troughcolor": "#151525", "bd": 0,
            "highlightthickness": 0, "orient": tk.HORIZONTAL, "font": ("Consolas", 7)
        }
        
        # Launch Distance slider
        tk.Label(self.challenge_frame, text="Launch Distance X (px):", **lbl_style).pack(anchor="w")
        self.scl_launch_x = tk.Scale(self.challenge_frame, from_=150, to=330, resolution=5, **scl_style)
        self.scl_launch_x.set(230)
        self.scl_launch_x.pack(fill=tk.X)
        
        # Launch Velocity slider
        tk.Label(self.challenge_frame, text="Launch Velocity Vz (km/s):", **lbl_style).pack(anchor="w", pady=(4, 0))
        self.scl_launch_vz = tk.Scale(self.challenge_frame, from_=2.0, to=12.0, resolution=0.2, **scl_style)
        self.scl_launch_vz.set(6.8)
        self.scl_launch_vz.pack(fill=tk.X)
        
        # Target Circular orbit guide info
        tk.Label(
            self.challenge_frame,
            text="* GOAL: circularize orbit at distance 230 px.\nTheoretical stable speed: ~7.2 km/s.",
            bg=self.bg_dark, fg="#5a5a6a", font=("Consolas", 7), justify=tk.LEFT
        ).pack(fill=tk.X, pady=6)
        
        btn_launch = tk.Button(
            self.challenge_frame, text="🚀 LAUNCH PROBE SAT", command=self.do_challenge_launch,
            bg="#8e24aa", fg="white", font=("Consolas", 8, "bold"), relief=tk.FLAT, activebackground="#ab47bc"
        )
        btn_launch.pack(fill=tk.X)

    def show_sandbox_spawner(self):
        self.challenge_frame.pack_forget()
        self.sandbox_frame.pack(fill=tk.X)

    def show_challenge_launcher(self):
        self.sandbox_frame.pack_forget()
        self.challenge_frame.pack(fill=tk.X)

    def set_sandbox_mode(self):
        self.engine.game_mode = "Sandbox"
        self.btn_sandbox_mode.config(bg="#112c3f", fg="#00e5ff")
        self.btn_challenge_mode.config(bg="#151525", fg="#a5a5b5")
        self.show_sandbox_spawner()
        # Reset system back to solar preset on switch
        self.on_preset_load("Solar System")

    def set_challenge_mode(self):
        self.engine.game_mode = "Challenge"
        self.btn_sandbox_mode.config(bg="#151525", fg="#a5a5b5")
        self.btn_challenge_mode.config(bg="#3a1e42", fg="#ff4081")
        self.show_challenge_launcher()
        # Load single central star preset for launching probe
        self.on_preset_load("Challenge Scenario")

    def do_sandbox_spawn(self):
        px = float(self.scl_pos_x.get())
        vz = float(self.scl_speed_z.get())
        r = float(self.scl_radius.get())
        color = self.color_var.get()
        
        # Inject standard circular orbital planet
        # Velocity in Z to spin circular around central Sol-Primary (at 0,0,0)
        self.engine.bodies.append(
            self.engine.bodies[0].__class__(
                radius=r,
                density=4.5,
                pos=self.engine.bodies[0].pos + self.engine.bodies[0].pos.__class__(px, 0.0, 0.0),
                vel=self.engine.bodies[0].pos.__class__(0.0, 0.0, vz),
                name=f"Asteroid {chr(65 + len(self.engine.bodies)%26)}",
                color=color
            )
        )

    def do_challenge_launch(self):
        dist_x = float(self.scl_launch_x.get())
        vel_vz = float(self.scl_launch_vz.get())
        self.on_launch_probe(dist_x, 0.0, 0.0, 0.0, 0.0, vel_vz)

    def init_visual_overlays(self):
        frame = tk.LabelFrame(
            self, text="HUD TACTICAL OVERLAYS", bg=self.bg_dark, fg=self.fg_cyan,
            font=self.font_title, padx=8, pady=8, relief=tk.FLAT, bd=1
        )
        frame.pack(fill=tk.X, pady=(0, 8))
        
        # Styles for Checkbuttons
        chk_style = {
            "bg": self.bg_dark, "fg": "#8a90a6", "selectcolor": "#151525",
            "activebackground": self.bg_dark, "activeforeground": "#ffffff",
            "font": self.font_label, "bd": 0, "highlightthickness": 0
        }
        
        # Toggles
        self.grid_var = tk.BooleanVar(value=self.renderer.show_grid)
        tk.Checkbutton(frame, text="General Relativity Warping Grid", variable=self.grid_var, command=self.toggle_grid, **chk_style).pack(anchor="w")
        
        self.pred_var = tk.BooleanVar(value=self.renderer.show_predictions)
        tk.Checkbutton(frame, text="Orbital Path Forecast Predictions", variable=self.pred_var, command=self.toggle_pred, **chk_style).pack(anchor="w")
        
        self.vector_var = tk.BooleanVar(value=self.renderer.show_vectors)
        tk.Checkbutton(frame, text="Tactical Speed & Gravity Vectors", variable=self.vector_var, command=self.toggle_vectors, **chk_style).pack(anchor="w")
        
        self.corona_var = tk.BooleanVar(value=self.renderer.show_corona)
        tk.Checkbutton(frame, text="Stellar Atmosphere Corona Glows", variable=self.corona_var, command=self.toggle_corona, **chk_style).pack(anchor="w")

    def toggle_grid(self): self.renderer.show_grid = self.grid_var.get()
    def toggle_pred(self): self.renderer.show_predictions = self.pred_var.get()
    def toggle_vectors(self): self.renderer.show_vectors = self.vector_var.get()
    def toggle_corona(self): self.renderer.show_corona = self.corona_var.get()

    def init_time_engine(self):
        frame = tk.LabelFrame(
            self, text="PHYSICS TIME WARP CONTROLLERS", bg=self.bg_dark, fg=self.fg_cyan,
            font=self.font_title, padx=8, pady=8, relief=tk.FLAT, bd=1
        )
        frame.pack(fill=tk.X)
        
        lbl_style = {"bg": self.bg_dark, "fg": "#8a90a6", "font": self.font_label}
        scl_style = {
            "bg": self.bg_dark, "fg": "#ffffff", "troughcolor": "#151525", "bd": 0,
            "highlightthickness": 0, "orient": tk.HORIZONTAL, "font": ("Consolas", 7)
        }
        
        # Play/Pause
        self.btn_pause = tk.Button(
            frame, text="⏸ FREEZE-FRAME SIM", command=self.toggle_pause_state,
            bg="#2a2a3e", fg="#ffffff", font=("Consolas", 8, "bold"), relief=tk.FLAT, activebackground="#3d3d56"
        )
        self.btn_pause.pack(fill=tk.X, pady=(0, 6))
        
        # Warp speed slider
        tk.Label(frame, text="Time Warp Speed:", **lbl_style).pack(anchor="w")
        self.scl_time = tk.Scale(
            frame, from_=0.1, to=3.0, resolution=0.1, command=self.update_time_multiplier, **scl_style
        )
        self.scl_time.set(1.0)
        self.scl_time.pack(fill=tk.X)

    def toggle_pause_state(self):
        self.is_paused = not self.is_paused
        if self.is_paused:
            self.btn_pause.config(text="▶ RESUME PHYSICS SIM", bg="#1b3f20", fg="#00ff66")
        else:
            self.btn_pause.config(text="⏸ FREEZE-FRAME SIM", bg="#2a2a3e", fg="#ffffff")

    def update_time_multiplier(self, val):
        self.time_multiplier = float(val)
