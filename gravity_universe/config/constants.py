# Global environmental and visual constants for the Astrophysics Game

WIDTH = 950
HEIGHT = 800
FOV = 600
G = 1.5  # Boosted for satisfying sandbox acceleration scales
TIME_STEP = 0.2
GLOBAL_SEED = 42

# --- TACTICAL VISUAL SYSTEMS ---
FORECAST_STEPS = 100        # How many steps to project future trajectories
FORECAST_DT = 0.3          # Time delta for future forecasts
GRID_LINES = 12            # Number of grid subdivisions on X-Z plane
GRID_SPACING = 60.0        # Spacing of 3D spacetime grid lines
WARP_CONSTANT = 3.5e-5     # Spacetime warping factor (General Relativity visual effect)
VECTOR_SCALE = 5.0         # Visual scaling factor for Velocity/Acceleration arrows
CORONA_GLOW_STEPS = 5      # Transparency gradient steps for stellar atmospheres
