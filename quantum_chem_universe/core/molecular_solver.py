import random
import math
from quantum_chem_universe.config.physics_constants import MAX_POINTS
from quantum_chem_universe.core.wave_functions import spatial_wave_function

def solve_molecular_orbital(n_A, l_A, m_A, n_B, l_B, m_B, R, is_bonding=True, sample_size=8000):
    """LCAO-MO (Linear Combination of Atomic Orbitals) spatial point cloud generator.
    Places Nucleus A at (-R/2, 0, 0) and Nucleus B at (R/2, 0, 0)."""
    num_samples = min(sample_size, MAX_POINTS)
    
    # 1. Establish boundary box containing both nuclei
    max_n = max(n_A, n_B)
    box_half = 2.5 * (max_n ** 2) + 5.0 * max_n + (R / 2.0)
    
    points = []
    
    # Evaluates LCAO superposition at a point
    def lcao_wave_function(x, y, z):
        # Distance vectors relative to Nucleus A (-R/2, 0, 0) and B (R/2, 0, 0)
        psi_A = spatial_wave_function(n_A, l_A, m_A, x + R/2.0, y, z)
        psi_B = spatial_wave_function(n_B, l_B, m_B, x - R/2.0, y, z)
        
        if is_bonding:
            return psi_A + psi_B
        else:
            return psi_A - psi_B

    # Metropolis walker init
    x, y, z = 0.0, 0.0, 0.0
    psi_curr = lcao_wave_function(x, y, z)
    p_curr = psi_curr ** 2
    
    # Propose step scale (scaled to total box dimension)
    step_scale = box_half * 0.15
    
    # Burn-in
    for _ in range(300):
        # 28% chance to teleport to cross bonding/anti-bonding node planes
        if random.random() < 0.28:
            nx = random.uniform(-box_half, box_half)
            ny = random.uniform(-box_half, box_half)
            nz = random.uniform(-box_half, box_half)
        else:
            nx = x + random.uniform(-step_scale, step_scale)
            ny = y + random.uniform(-step_scale, step_scale)
            nz = z + random.uniform(-step_scale, step_scale)
        
        psi_next = lcao_wave_function(nx, ny, nz)
        p_next = psi_next ** 2
        
        if p_curr < 1e-20:
            alpha = 1.0
        else:
            alpha = p_next / p_curr
            
        if random.random() <= alpha:
            x, y, z = nx, ny, nz
            psi_curr = psi_next
            p_curr = p_next

    # Sampling Loop
    iterations = 0
    max_iterations = num_samples * 15
    
    while len(points) < num_samples and iterations < max_iterations:
        iterations += 1
        
        if random.random() < 0.28:
            nx = random.uniform(-box_half, box_half)
            ny = random.uniform(-box_half, box_half)
            nz = random.uniform(-box_half, box_half)
        else:
            nx = x + random.uniform(-step_scale, step_scale)
            ny = y + random.uniform(-step_scale, step_scale)
            nz = z + random.uniform(-step_scale, step_scale)
        
        # Enforce boundary box
        if abs(nx) > box_half or abs(ny) > box_half or abs(nz) > box_half:
            continue
            
        psi_next = lcao_wave_function(nx, ny, nz)
        p_next = psi_next ** 2
        
        if p_curr < 1e-25:
            alpha = 1.0
        else:
            alpha = p_next / p_curr
            
        if random.random() <= alpha:
            x, y, z = nx, ny, nz
            psi_curr = psi_next
            p_curr = p_next
            
            phase_sign = 1 if psi_curr >= 0 else -1
            points.append((x, y, z, psi_curr, phase_sign))
            
    # Fallback
    if len(points) < num_samples:
        for _ in range(num_samples - len(points)):
            rx = random.uniform(-box_half, box_half)
            ry = random.uniform(-box_half, box_half)
            rz = random.uniform(-box_half, box_half)
            psi = lcao_wave_function(rx, ry, rz)
            points.append((rx, rz, rz, psi, 1 if psi >= 0 else -1))
            
    return points
