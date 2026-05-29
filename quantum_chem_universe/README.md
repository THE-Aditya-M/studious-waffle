# ⚛️ QUANTUM CHEM LAB: 3D SCHRÖDINGER ORBITAL SIMULATOR

A mathematically exact, pure Python 3.15 scientific visualization sandbox and simulator modeling the time-independent Schrödinger wave equation, orbital spherical harmonics, and Molecular Orbital (MO) LCAO-MO theory, entirely from scratch without third-party graphics or math modules.

---

## Decoupled HPC Architecture

The codebase operates like a decoupled high-performance computing (HPC) rendering pipeline:

```
quantum_chem_universe/
│
├── config/                      # Global Quantum Matrices & Scale Settings
│   ├── __init__.py              # Exports scale bounds
│   └── physics_constants.py     # Bohr radius (a_0), Planck constant scales, Max Points
│
├── core/                        # The Quantum Engine Core (Mathematical Solvers)
│   ├── __init__.py              # Exports wave solvers
│   ├── math_utils.py            # Legendre & Laguerre orthogonal polynomial recurrences
│   ├── wave_functions.py        # Spherical coordinates, radial & angular real harmonics
│   ├── atomic_solver.py         # Metropolis-Hastings Monte Carlo space probability sampler
│   └── molecular_solver.py      # LCAO-MO molecular superposition solver
│
├── graphics/                    # Custom 3D Graphics Engine (micro3D PointCloud)
│   ├── __init__.py              # Exports cameras and painters
│   ├── camera.py                # 3D transforms, rotation matrices, projection equations
│   ├── renderer.py              # Z-sorted perspective projection rasterizer
│   └── primitives.py            # Point3D and PointCloud wrappers
│
├── gui/                         # Split-Screen Dynamic Control Center
│   ├── __init__.py              # Exports HUD widgets
│   ├── view_manager.py          # State switcher (Toggles between ATOM and MOLECULE mode)
│   ├── atom_panel.py            # Sliders for n, l, m quantum numbers + sample limits
│   ├── molecule_panel.py        # Distance sliders + constructive/destructive interference toggles
│   └── quantum_metrics.py       # Scores board (Energy eV, nodes count, discovery probabilities)
│
└── main.py                      # Application bootstrap, auto-rotation & dragging gestures
```

---

## Quantum Mechanics Theory Overview

### 1. Radial Component ($R_{n,l}$)
Computes the probability density envelope based on Bohr radius scales ($a_0$) and exponential decays, using Associated Laguerre orthogonal polynomials evaluated via stable recurrence relation:
$$R_{n,l}(r) = \sqrt{\left(\frac{2}{n a_0}\right)^3 \frac{(n-l-1)!}{2n [(n+l)!]^3}} e^{-r / (n a_0)} \left(\frac{2r}{n a_0}\right)^l L_{n-l-1}^{2l+1}\left(\frac{2r}{n a_0}\right)$$

### 2. Angular Harmonics ($Y_l^m$)
Solves real spatial spherical harmonics orientations to project standard dumbbells, cloverleafs, and donuts instead of pure complex rotations:
- For $m = 0$: $Y_l^0(\theta, \phi) = N_{l,0} P_l^0(\cos\theta)$
- For $m > 0$: $Y_{l,m}^{\text{real}}(\theta, \phi) = \sqrt{2} N_{l,m} P_l^m(\cos\theta) \cos(m\phi)$
- For $m < 0$: $Y_{l,m}^{\text{real}}(\theta, \phi) = \sqrt{2} N_{l,|m|} P_l^{|m|}(\cos\theta) \sin(|m|\phi)$
where $P_l^m$ is the Associated Legendre Polynomial evaluated using three-term recurrences.

### 3. Metropolis-Hastings Probability Space Sampler
To map out the spatial wave function cloud, `atomic_solver.py` runs a Metropolis-Hastings walk, accepting proposed steps $(\mathbf{x} \rightarrow \mathbf{x}')$ with acceptance probability:
$$\alpha = \min\left(1, \frac{|\Psi(\mathbf{x}')|^2}{|\Psi(\mathbf{x})|^2}\right)$$
Points are colored based on orbital phase sign:
- **Positive Phase ($\Psi \ge 0$)**: Neon Cyan (`#00e5ff`)
- **Negative Phase ($\Psi < 0$)**: Hot Pink (`#ff4081`)

### 4. Molecular Orbital (LCAO-MO) Superposition
Molecular orbitals are modeled by placing Nucleus A at $(-R/2, 0, 0)$ and B at $(R/2, 0, 0)$ and applying spatial superposition offsets:
- **Bonding ($\Psi_+$)**: $\Psi_+(\mathbf{x}) = \psi_A(\mathbf{x} + \mathbf{R}/2) + \psi_B(\mathbf{x} - \mathbf{R}/2)$ (Constructive)
- **Anti-bonding ($\Psi_-$)**: $\Psi_-(\mathbf{x}) = \psi_A(\mathbf{x} + \mathbf{R}/2) - \psi_B(\mathbf{x} - \mathbf{R}/2)$ (Destructive, forcing a zero-density nodal plane at $x=0$)

---

## 3D Z-Sorted Render Pipeline

The custom graphics pipeline rotates 3D coordinate matrices using trigonometric Euler multipliers, translates spatial offsets (zoom, pan, focal length), and rasterizes phase-colored points:
1. Projects coordinates with perspective depth division ($\frac{X}{Z}$, $\frac{Y}{Z}$).
2. Z-sorts point fragments and nuclei from back to front (largest depth first) to render occlusions cleanly.
3. Renders solid white nuclear cores with gold outlines and text label overlays at their respective centers of mass.
python -m quantum_chem_universe.main