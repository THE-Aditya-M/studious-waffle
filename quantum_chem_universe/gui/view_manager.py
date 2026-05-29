import tkinter as tk

class ViewManager:
    def __init__(self, sidebar_container, atom_panel, molecule_panel, on_mode_change_callback):
        self.container = sidebar_container
        self.atom_panel = atom_panel
        self.molecule_panel = molecule_panel
        self.on_mode_change_callback = on_mode_change_callback
        
        self.active_mode = "Atom" # Default starting mode
        
    def switch_to_atom(self):
        self.active_mode = "Atom"
        self.molecule_panel.pack_forget()
        self.atom_panel.pack(fill=tk.BOTH, expand=True)
        self.on_mode_change_callback("Atom")

    def switch_to_molecule(self):
        self.active_mode = "Molecule"
        self.atom_panel.pack_forget()
        self.molecule_panel.pack(fill=tk.BOTH, expand=True)
        self.on_mode_change_callback("Molecule")
