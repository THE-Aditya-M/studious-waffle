import tkinter as tk

class MetricsFrame(tk.LabelFrame):
    def __init__(self, parent, engine, on_camera_track_toggle, on_destroy_body, **kwargs):
        super().__init__(
            parent,
            text="COSMIC HUD & TACTICAL REGISTRY",
            padx=15,
            pady=15,
            bg="#0b0b16",
            fg="#00e5ff",
            font=("Consolas", 10, "bold"),
            relief=tk.FLAT,
            bd=1,
            **kwargs
        )
        self.engine = engine
        self.on_camera_track_toggle = on_camera_track_toggle
        self.on_destroy_body = on_destroy_body
        
        self.pack(fill=tk.X, pady=(0, 12))
        
        # Styles
        self.lbl_style = {"bg": "#0b0b16", "fg": "#8a90a6", "font": ("Consolas", 8), "anchor": "w"}
        self.val_style = {"bg": "#0b0b16", "fg": "#ffffff", "font": ("Consolas", 8, "bold"), "anchor": "e"}
        
        # --- GAME MODE STATUS BOARD ---
        self.init_status_board()
        
        # Divider
        self.div1 = tk.Frame(self, height=1, bg="#1e1e38")
        self.div1.pack(fill=tk.X, pady=10)
        
        # --- BODY INSPECTOR FRAME ---
        self.init_inspector_panel()

    def init_status_board(self):
        self.status_frame = tk.Frame(self, bg="#0b0b16")
        self.status_frame.pack(fill=tk.X)
        
        # Mode Title
        self.lbl_hud_mode = tk.Label(
            self.status_frame, text="MODE: SANDBOX SANDBOX",
            bg="#0b0b16", fg="#00e5ff", font=("Consolas", 9, "bold"), anchor="w"
        )
        self.lbl_hud_mode.pack(fill=tk.X, pady=(0, 5))
        
        # Challenge HUD elements (hidden by default unless in challenge mode)
        self.challenge_hud = tk.Frame(self.status_frame, bg="#0b0b16")
        self.challenge_hud.pack(fill=tk.X)
        
        self.lbl_challenge_status = tk.Label(
            self.challenge_hud, text="STATUS: LAUNCH PAD VACANT",
            bg="#0b0b16", fg="#ffcc00", font=("Consolas", 8, "bold"), anchor="w"
        )
        self.lbl_challenge_status.pack(fill=tk.X, pady=2)
        
        score_row = tk.Frame(self.challenge_hud, bg="#0b0b16")
        score_row.pack(fill=tk.X, pady=2)
        tk.Label(score_row, text="Launch Challenge Score:", **self.lbl_style).pack(side=tk.LEFT)
        self.lbl_score_val = tk.Label(score_row, text="00000", bg="#0b0b16", fg="#00ff66", font=("Consolas", 9, "bold"))
        self.lbl_score_val.pack(side=tk.RIGHT)

    def init_inspector_panel(self):
        self.inspector_frame = tk.Frame(self, bg="#0b0b16")
        self.inspector_frame.pack(fill=tk.X)
        
        self.lbl_insp_title = tk.Label(
            self.inspector_frame, text="TARGET SCIENTIFIC INSPECTOR",
            bg="#0b0b16", fg="#ff4081", font=("Consolas", 9, "bold"), anchor="w"
        )
        self.lbl_insp_title.pack(fill=tk.X, pady=(0, 6))
        
        # Placeholder when nothing selected
        self.lbl_no_selection = tk.Label(
            self.inspector_frame,
            text="[ LOCK AN OBJECT IN THE VIEWPORT\nTO INITIATE TELEMETRY INSPECTION ]",
            bg="#0b0b16", fg="#5a5a6a", font=("Consolas", 8), justify=tk.CENTER, pady=15
        )
        self.lbl_no_selection.pack(fill=tk.X)
        
        # Metric rows (packed inside container frame)
        self.metrics_container = tk.Frame(self.inspector_frame, bg="#0b0b16")
        
        def create_metric_row(label):
            row = tk.Frame(self.metrics_container, bg="#0b0b16")
            row.pack(fill=tk.X, pady=2)
            tk.Label(row, text=label, **self.lbl_style).pack(side=tk.LEFT)
            val = tk.Label(row, text="N/A", **self.val_style)
            val.pack(side=tk.RIGHT)
            return val
            
        self.val_name = create_metric_row("Name:")
        self.val_mass = create_metric_row("Mass:")
        self.val_speed = create_metric_row("Speed:")
        self.val_dist = create_metric_row("Barycentric Distance:")
        self.val_circ = create_metric_row("Circularity Error:")
        
        # Interactive buttons inside inspector
        self.btn_frame = tk.Frame(self.metrics_container, bg="#0b0b16", pady=8)
        self.btn_frame.pack(fill=tk.X)
        
        self.btn_track = tk.Button(
            self.btn_frame, text="TRACK WITH CAMERA", command=self.on_camera_track_toggle,
            bg="#112c3f", fg="#00e5ff", font=("Consolas", 8, "bold"), relief=tk.FLAT, activebackground="#1c3e56"
        )
        self.btn_track.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=2)
        
        self.btn_destroy = tk.Button(
            self.btn_frame, text="DESTROY PLANET", command=self.on_destroy_body,
            bg="#3b0f20", fg="#ff4081", font=("Consolas", 8, "bold"), relief=tk.FLAT, activebackground="#521d33"
        )
        self.btn_destroy.pack(side=tk.RIGHT, fill=tk.X, expand=True, padx=2)

    def update_metrics(self, engine):
        # 1. Update Game HUD Status Board
        self.lbl_hud_mode.config(
            text=f"MODE: {engine.game_mode.upper()} MODE",
            fg="#00e5ff" if engine.game_mode == "Sandbox" else "#ff4081"
        )
        
        if engine.game_mode == "Challenge":
            self.challenge_hud.pack(fill=tk.X)
            self.lbl_challenge_status.config(text=f"LAUNCH STATUS: {engine.challenge_status}")
            self.lbl_score_val.config(text=f"{engine.challenge_score:05d}")
        else:
            self.challenge_hud.pack_forget()

        # 2. Update Selected Body Inspector
        body = engine.selected_body
        
        if not body or body not in engine.bodies:
            # Hide metrics, show placeholder
            self.metrics_container.pack_forget()
            self.lbl_no_selection.pack(fill=tk.X)
            engine.selected_body = None
            if engine.follow_body not in engine.bodies:
                engine.follow_body = None
        else:
            # Show metrics, hide placeholder
            self.lbl_no_selection.pack_forget()
            self.metrics_container.pack(fill=tk.X)
            
            # Fill metrics values
            self.val_name.config(text=body.name, fg=body.color)
            self.val_mass.config(text=f"{body.mass:,.0f} Mt")
            self.val_speed.config(text=f"{body.vel.length():,.1f} km/s")
            
            # Distance from barycenter (or central star)
            central_star = next((b for b in engine.bodies if "Sol" in b.name or "Primary" in b.name), None)
            if central_star and central_star != body:
                dist = (body.pos - central_star.pos).length()
                self.val_dist.config(text=f"{dist:,.1f} px")
                
                # Circularity error
                v_act = body.vel.length()
                v_circ = math.sqrt((1.5 * central_star.mass) / dist) if central_star.mass > 0 else 1.0
                circ_err = abs(v_act - v_circ) / v_circ
                self.val_circ.config(text=f"{circ_err*100:.1f}%", fg="#ffcc00" if circ_err > 0.15 else "#00ff66")
            else:
                self.val_dist.config(text=f"{body.pos.length():,.1f} px (Origin)")
                self.val_circ.config(text="N/A")
                
            # Toggle track camera button text
            if engine.follow_body == body:
                self.btn_track.config(text="STOP TRACKING", bg="#ff5500", fg="white")
            else:
                self.btn_track.config(text="TRACK WITH CAMERA", bg="#112c3f", fg="#00e5ff")
