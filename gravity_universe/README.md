# 🚀 ORBITAL LABS: 3D SPACE-TIME SIMULATOR & ASTROPHYSICS GAME

A mathematically rigorous N-body gravity simulator, orbital mechanics sandbox, and high-fidelity visualizer built in pure Python 3 using Tkinter and a custom 3D projection engine (`micro3D`). 

Explore stable star clusters, witness general relativity coordinate grid bending under stellar masses, lock target satellites with glowing sci-fi brackets, and try to circularize orbits in the Launch Probe Challenge mode!

---

## Clean Modular Architecture

The simulation engine is decoupled into highly cohesive, pure mathematical and visual submodules:

```
gravity_universe/
│
├── config/                  # Global environmental & visual constants
│   ├── __init__.py          # Exports constants
│   └── constants.py         # Window sizes, G, forecast lengths, GR warping factor
│
├── core/                    # The Advanced Astrophysics Engine
│   ├── __init__.py          # Exports core components
│   ├── physics_engine.py    # RK4 Integrator, preset scenario loader, challenge state tracker
│   ├── collision.py         # Momentum-conserving merges, follow target re-routers
│   └── vectors.py           # Robust Vector3D helper class
│
├── graphics/                # Custom 3D Graphics Module (micro3D)
│   ├── __init__.py          # Exports camera and renderer
│   ├── camera.py            # Rotations, translations, panning and zoom matrices
│   ├── renderer.py          # Unified Z-buffer depth-sorted canvas painter
│   └── structures.py        # Vertex, Arrow, and Warped spacetime coordinate grids
│
├── gui/                     # Tactical User Interface Management
│   ├── __init__.py          # Exports GUI HUD panels
│   ├── control_panel.py     # Presets grid, launch challenge sliders, visual toggle overlays
│   └── metrics_frame.py     # Telemetry body inspectors & game scoreboard HUD
│
└── main.py                  # Tkinter bootstrap, mouse click selectors & shake loop
```

---

## Deep Mathematical & Physical Models

### 1. Runge-Kutta 4th-Order Integration
Instead of simple Euler approximations which suffer from orbital decay, the core N-Body engine computes orbits using the **Fourth-Order Runge-Kutta (RK4) Integration** method:
$$\mathbf{x}_{n+1} = \mathbf{x}_n + \frac{h}{6}(\mathbf{k}_1 + 2\mathbf{k}_2 + 2\mathbf{k}_3 + \mathbf{k}_4)$$
$$\mathbf{k}_1 = \mathbf{v}_n, \quad \mathbf{k}_2 = \mathbf{v}_n + \frac{h}{2}\mathbf{a}(\mathbf{x}_n, \mathbf{k}_1), \quad \dots$$
This guarantees stable, perfect circular orbits in our preset astronomical systems.

### 2. Inelastic Momentum Merging & Target Re-routing
When two physical bodies overlap ($d < r_1 + r_2$), the collision handler combines their mass, updates their radius based on combined volume, and conserves linear momentum:
$$\mathbf{v}_{\text{final}} = \frac{m_1\mathbf{v}_1 + m_2\mathbf{v}_2}{m_1 + m_2}$$
If the secondary body was currently inspected or followed by the viewport camera, the engine smoothly redirects target locks to the primary body!

---

## Over-Engineered Game & Visual Systems

### 1. General Relativity Warped Spacetime Grid
Renders a 3D coordinate mesh on the X-Z plane that dynamically bends and warps downward near planetary mass concentrations in real-time, visualizing gravitational potential fields:
$$Y_{\text{warp}} = \sum_{i} -\frac{G \cdot m_i}{\sqrt{(x - x_i)^2 + (z - z_i)^2 + \epsilon}} \cdot \text{scale}$$

### 2. Fast Future Trajectory Forecasts
Runs a lightweight, high-speed copy of the N-body physics engine in the background to predict and draw future orbital paths (dashed lines matching planet colors) up to 100 steps ahead in real-time.

### 3. Tactical Vector Visualizers
Toggleable 3D arrows extending from planet centers:
- **Velocity Vectors (Green)**: Magnified magnitude displaying direction and velocity in real-time.
- **Acceleration Vectors (Red)**: Illustrates the instantaneous gravitational force pull vector from all other bodies.

### 4. Interactive Telemetry Lock Inspector
Left-clicking any body in the viewport centers the HUD on it, showing:
- Real-time mass, radius, and current velocity.
- Circularity Error (deviation from theoretical Keplerian speed $v = \sqrt{GM/r}$).
- **Track Camera (Follow Mode)**: Centers the viewport on the selected body, keeping it perfectly focused while it orbits!

### 5. Launch Probe Challenge Mode
Switch from Sandbox into Challenge mode to launch an orbital probe from a scientific platform. Sliders let you set launch distance and speed. Achieve a circular orbit (deviation < 15%) for 120 seconds to achieve a perfect high score!

---

## Viewport Gestures & Polish

1. **Left-Click & Drag**: Rotates camera yaw and pitch.
2. **Right-Click & Drag**: Pans viewport camera coordinates.
3. **Scroll Wheel / Touchpad scroll**: Controls real-time zooming.
4. **Visceral Screen Shake**: Colliding massive objects trigger a dynamic, decaying viewport camera shake.
