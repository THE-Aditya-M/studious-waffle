import tkinter as tk

class AtomPanel(tk.LabelFrame):
    def __init__(self, parent, on_params_change, **kwargs):
        super().__init__(
            parent,
            text="ATOMIC QUANTUM NUMBERS",
            padx=10,
            pady=10,
            bg="#0b0b16",
            fg="#00e5ff",
            font=("Consolas", 9, "bold"),
            relief=tk.FLAT,
            bd=1,
            **kwargs
        )
        self.on_params_change = on_params_change
        
        lbl_style = {"bg": "#0b0b16", "fg": "#8a90a6", "font": ("Consolas", 8)}
        scl_style = {
            "bg": "#0b0b16", "fg": "#ffffff", "troughcolor": "#151525", "bd": 0,
            "highlightthickness": 0, "orient": tk.HORIZONTAL, "font": ("Consolas", 7)
        }
        
        # 1. Slider n (1 to 4)
        tk.Label(self, text="Principle Shell (n):", **lbl_style).pack(anchor="w")
        self.scl_n = tk.Scale(self, from_=1, to=6, command=self.on_n_change, **scl_style)
        self.scl_n.set(2)
        self.scl_n.pack(fill=tk.X, pady=(0, 6))
        
        # 2. Slider l (0 to n-1)
        tk.Label(self, text="Sub-Shell Orbital (l):", **lbl_style).pack(anchor="w")
        self.scl_l = tk.Scale(self, from_=0, to=1, command=self.on_l_change, **scl_style)
        self.scl_l.set(1)
        self.scl_l.pack(fill=tk.X, pady=(0, 6))
        
        # 3. Slider m (-l to +l)
        tk.Label(self, text="Magnetic Direction (m):", **lbl_style).pack(anchor="w")
        self.scl_m = tk.Scale(self, from_=-1, to=1, command=self.trigger_change, **scl_style)
        self.scl_m.set(0)
        self.scl_m.pack(fill=tk.X, pady=(0, 6))
        
        # 4. Slider Samples Count
        tk.Label(self, text="Stochastic Samples Resolution:", **lbl_style).pack(anchor="w")
        self.scl_samples = tk.Scale(self, from_=2000, to=150000, resolution=1000, command=self.trigger_change, **scl_style)
        self.scl_samples.set(6000)
        self.scl_samples.pack(fill=tk.X)

    def on_n_change(self, val):
        n = int(val)
        # Constrain max Azimuthal number l to n-1
        current_l = self.scl_l.get()
        new_max_l = n - 1
        self.scl_l.config(to=new_max_l)
        if current_l > new_max_l:
            self.scl_l.set(new_max_l)
            
        self.trigger_change(None)

    def on_l_change(self, val):
        l = int(val)
        # Constrain Magnetic number m to [-l, l]
        current_m = self.scl_m.get()
        self.scl_m.config(from_=-l, to=l)
        if current_m < -l:
            self.scl_m.set(-l)
        elif current_m > l:
            self.scl_m.set(l)
            
        self.trigger_change(None)

    def trigger_change(self, val):
        n = self.scl_n.get()
        l = self.scl_l.get()
        m = self.scl_m.get()
        samples = self.scl_samples.get()
        self.on_params_change(n, l, m, samples)
