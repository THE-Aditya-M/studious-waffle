import tkinter as tk

class QuantumMetrics(tk.LabelFrame):
    def __init__(self, parent, **kwargs):
        super().__init__(
            parent,
            text="QUANTUM TELEMETRY BOARD",
            padx=15,
            pady=15,
            bg="#0b0b16",
            fg="#00e5ff",
            font=("Consolas", 10, "bold"),
            relief=tk.FLAT,
            bd=1,
            **kwargs
        )
        self.pack(fill=tk.X, pady=(0, 15))
        
        # Column weights
        self.grid_columnconfigure(1, weight=1)
        
        # Styles
        self.lbl_style = {"bg": "#0b0b16", "fg": "#8a90a6", "font": ("Consolas", 9), "anchor": "w"}
        self.val_style = {"bg": "#0b0b16", "fg": "#ffffff", "font": ("Consolas", 9, "bold"), "anchor": "e"}
        
        # 1. Total energy state
        tk.Label(self, text="Theoretical Energy E_n:", **self.lbl_style).grid(row=0, column=0, sticky="w", pady=3)
        self.lbl_energy = tk.Label(self, text="-13.60 eV", bg="#0b0b16", fg="#ff4081", font=("Consolas", 9, "bold"), anchor="e")
        self.lbl_energy.grid(row=0, column=1, sticky="e", pady=3)
        
        # 2. Angular Nodes
        tk.Label(self, text="Angular Nodes (l):", **self.lbl_style).grid(row=1, column=0, sticky="w", pady=3)
        self.lbl_ang_nodes = tk.Label(self, text="0", **self.val_style)
        self.lbl_ang_nodes.grid(row=1, column=1, sticky="e", pady=3)
        
        # 3. Radial Nodes
        tk.Label(self, text="Radial Nodes (n-l-1):", **self.lbl_style).grid(row=2, column=0, sticky="w", pady=3)
        self.lbl_rad_nodes = tk.Label(self, text="0", **self.val_style)
        self.lbl_rad_nodes.grid(row=2, column=1, sticky="e", pady=3)
        
        # 4. Total Nodes
        tk.Label(self, text="Total Nodal Surfaces:", **self.lbl_style).grid(row=3, column=0, sticky="w", pady=3)
        self.lbl_total_nodes = tk.Label(self, text="0", bg="#0b0b16", fg="#ffcc00", font=("Consolas", 9, "bold"), anchor="e")
        self.lbl_total_nodes.grid(row=3, column=1, sticky="e", pady=3)
        
        # Divider
        div = tk.Frame(self, height=1, bg="#1e1e38")
        div.grid(row=4, column=0, columnspan=2, sticky="ew", pady=8)
        
        # 5. Electron discovery probability
        tk.Label(self, text="Discovery Probability P:", **self.lbl_style).grid(row=5, column=0, sticky="w", pady=3)
        self.lbl_prob = tk.Label(self, text="> 95.0% (Bound)", bg="#0b0b16", fg="#00ff66", font=("Consolas", 9, "bold"), anchor="e")
        self.lbl_prob.grid(row=5, column=1, sticky="e", pady=3)

    def update_metrics_atom(self, n, l, m):
        # E_n = -13.6 / n^2 eV
        energy = -13.6 / (n ** 2)
        self.lbl_energy.config(text=f"{energy:.2f} eV", fg="#ff4081")
        
        ang_n = l
        rad_n = n - l - 1
        tot_n = n - 1
        
        self.lbl_ang_nodes.config(text=str(ang_n))
        self.lbl_rad_nodes.config(text=str(rad_n))
        self.lbl_total_nodes.config(text=str(tot_n), fg="#ffcc00")
        self.lbl_prob.config(text="~ 97.4% (Bound)")

    def update_metrics_molecule(self, na, la, ma, nb, lb, mb, is_bonding):
        # Estimated energies of molecule based on individual orbitals
        energy_a = -13.6 / (na ** 2)
        energy_b = -13.6 / (nb ** 2)
        
        # LCAO: bonding splits lower, anti-bonding higher
        if is_bonding:
            energy_mo = (energy_a + energy_b) * 0.5 - 1.2
            nodes_mo = (na - 1) + (nb - 1)
            self.lbl_energy.config(text=f"{energy_mo:.2f} eV (Bonding)", fg="#00ff66")
        else:
            energy_mo = (energy_a + energy_b) * 0.5 + 1.4
            # anti-bonding adds a nodal plane between the two nuclei
            nodes_mo = (na - 1) + (nb - 1) + 1
            self.lbl_energy.config(text=f"{energy_mo:.2f} eV (Anti-Bonding)", fg="#ff4081")
            
        self.lbl_ang_nodes.config(text=f"{la} (A) + {lb} (B)")
        self.lbl_rad_nodes.config(text=f"{na-la-1} (A) + {nb-lb-1} (B)")
        self.lbl_total_nodes.config(text=str(nodes_mo), fg="#ffcc00")
        self.lbl_prob.config(text="~ 93.8% (Bonded)")
