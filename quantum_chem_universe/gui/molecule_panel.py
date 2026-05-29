import tkinter as tk

class MoleculePanel(tk.LabelFrame):
    def __init__(self, parent, on_molecule_params_change, **kwargs):
        super().__init__(
            parent,
            text="MOLECULAR INTERFERENCE (LCAO-MO)",
            padx=10,
            pady=10,
            bg="#0b0b16",
            fg="#ff4081",
            font=("Consolas", 9, "bold"),
            relief=tk.FLAT,
            bd=1,
            **kwargs
        )
        self.on_molecule_params_change = on_molecule_params_change
        
        lbl_style = {"bg": "#0b0b16", "fg": "#8a90a6", "font": ("Consolas", 8)}
        scl_style = {
            "bg": "#0b0b16", "fg": "#ffffff", "troughcolor": "#151525", "bd": 0,
            "highlightthickness": 0, "orient": tk.HORIZONTAL, "font": ("Consolas", 7)
        }
        
        # 1. OptionMenu for Atom A species orbital selection
        opt_frame = tk.Frame(self, bg="#0b0b16")
        opt_frame.pack(fill=tk.X, pady=2)
        
        tk.Label(opt_frame, text="Orbital Atom A:", **lbl_style).pack(side=tk.LEFT)
        self.orb_A_var = tk.StringVar(value="2pz")
        self.menu_A = tk.OptionMenu(opt_frame, self.orb_A_var, "1s", "2s", "2px", "2py", "2pz", "3dz2", command=self.trigger_change)
        self.menu_A.config(bg="#151525", fg="#ffffff", relief=tk.FLAT, bd=0, font=("Consolas", 8))
        self.menu_A["menu"].config(bg="#151525", fg="#ffffff", font=("Consolas", 8))
        self.menu_A.pack(side=tk.RIGHT)
        
        # 2. OptionMenu for Atom B species orbital selection
        opt_frame2 = tk.Frame(self, bg="#0b0b16")
        opt_frame2.pack(fill=tk.X, pady=4)
        
        tk.Label(opt_frame2, text="Orbital Atom B:", **lbl_style).pack(side=tk.LEFT)
        self.orb_B_var = tk.StringVar(value="2pz")
        self.menu_B = tk.OptionMenu(opt_frame2, self.orb_B_var, "1s", "2s", "2px", "2py", "2pz", "3dz2", command=self.trigger_change)
        self.menu_B.config(bg="#151525", fg="#ffffff", relief=tk.FLAT, bd=0, font=("Consolas", 8))
        self.menu_B["menu"].config(bg="#151525", fg="#ffffff", font=("Consolas", 8))
        self.menu_B.pack(side=tk.RIGHT)
        
        # Mapping orbital name to (n, l, m) values
        self.orbital_map = {
            "1s": (1, 0, 0),
            "2s": (2, 0, 0),
            "2px": (2, 1, -1),
            "2py": (2, 1, 1),
            "2pz": (2, 1, 0),
            "3dz2": (3, 2, 0)
        }
        
        # 3. Inter-Nuclear Bond Distance R Slider
        tk.Label(self, text="Bond Distance R (Bohr):", **lbl_style).pack(anchor="w", pady=(6, 0))
        self.scl_R = tk.Scale(self, from_=1.5, to=8.0, resolution=0.2, command=self.trigger_change, **scl_style)
        self.scl_R.set(4.0)
        self.scl_R.pack(fill=tk.X, pady=(0, 6))
        
        # 4. Bonding (+) / Anti-bonding (-) Interference toggle
        tk.Label(self, text="Orbital Interference Type:", **lbl_style).pack(anchor="w")
        
        btn_row = tk.Frame(self, bg="#0b0b16", pady=4)
        btn_row.pack(fill=tk.X)
        
        self.is_bonding = True
        self.btn_bonding = tk.Button(btn_row, text="[+] BONDING (Sigma/Pi)", command=self.set_bonding, bg="#112c3f", fg="#00e5ff", font=("Consolas", 8, "bold"), relief=tk.FLAT)
        self.btn_bonding.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=1)
        
        self.btn_antibonding = tk.Button(btn_row, text="[-] ANTI-BONDING (*)", command=self.set_antibonding, bg="#151525", fg="#a5a5b5", font=("Consolas", 8, "bold"), relief=tk.FLAT)
        self.btn_antibonding.pack(side=tk.RIGHT, fill=tk.X, expand=True, padx=1)

    def set_bonding(self):
        self.is_bonding = True
        self.btn_bonding.config(bg="#112c3f", fg="#00e5ff")
        self.btn_antibonding.config(bg="#151525", fg="#a5a5b5")
        self.trigger_change(None)

    def set_antibonding(self):
        self.is_bonding = False
        self.btn_bonding.config(bg="#151525", fg="#a5a5b5")
        self.btn_antibonding.config(bg="#3b0f20", fg="#ff4081")
        self.trigger_change(None)

    def trigger_change(self, val):
        a_orb = self.orb_A_var.get()
        b_orb = self.orb_B_var.get()
        
        na, la, ma = self.orbital_map[a_orb]
        nb, lb, mb = self.orbital_map[b_orb]
        
        r_val = float(self.scl_R.get())
        
        # Report back molecular configurations
        self.on_molecule_params_change(na, la, ma, nb, lb, mb, r_val, self.is_bonding)
