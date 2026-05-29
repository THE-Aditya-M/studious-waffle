import random
import math
from quantum_chem_universe.config.physics_constants import MAX_POINTS
from quantum_chem_universe.core.wave_functions import spatial_wave_function

def solve_atomic_orbital(n, l, m, sample_size=8000):
    """Metropolis-Hastings Monte Carlo stochastic space sampler to build the orbital electron cloud.
    Returns lists of (x, y, z, psi, phase_sign)."""
    # Constrain sample size to prevent layout lag
    num_samples = min(sample_size, MAX_POINTS)
    
    # 1. Establish spatial boundary box based on orbital shell size
    # Orbital radius roughly scales with n^2
    box_half = 2.5 * (n ** 2) + 5.0 * n
    
    points = []
    
    # Initialize walker position
    x, y, z = box_half * 0.4, box_half * 0.4, box_half * 0.4
    psi_curr = spatial_wave_function(n, l, m, x, y, z)
    p_curr = psi_curr ** 2
    
    # Propose step scale (scaled to total box dimension)
    step_scale = box_half * 0.15
    
    # Burn-in steps to reach equilibrium
    for _ in range(300):
        # 28% chance to teleport to ensure even lobe exploration
        if random.random() < 0.28:
            nx = random.uniform(-box_half, box_half)
            ny = random.uniform(-box_half, box_half)
            nz = random.uniform(-box_half, box_half)
        else:
            nx = x + random.uniform(-step_scale, step_scale)
            ny = y + random.uniform(-step_scale, step_scale)
            nz = z + random.uniform(-step_scale, step_scale)
        
        psi_next = spatial_wave_function(n, l, m, nx, ny, nz)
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
    max_iterations = num_samples * 15 # Avoid infinite loops
    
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
        
        # Enforce boundary box containment
        if abs(nx) > box_half or abs(ny) > box_half or abs(nz) > box_half:
            continue
            
        psi_next = spatial_wave_function(n, l, m, nx, ny, nz)
        p_next = psi_next ** 2
        
        if p_curr < 1e-25:
            alpha = 1.0
        else:
            alpha = p_next / p_curr
            
        # Metropolis accept/reject
        if random.random() <= alpha:
            x, y, z = nx, ny, nz
            psi_curr = psi_next
            p_curr = p_next
            
            # Store point if it has meaningful probability density
            phase_sign = 1 if psi_curr >= 0 else -1
            points.append((x, y, z, psi_curr, phase_sign))
            
    # Fallback in case sampler gets stuck: fill with uniform random samples
    if len(points) < num_samples:
        for _ in range(num_samples - len(points)):
            rx = random.uniform(-box_half, box_half)
            ry = random.uniform(-box_half, box_half)
            rz = random.uniform(-box_half, box_half)
            psi = spatial_wave_function(n, l, m, rx, ry, rz)
            points.append((rx, ry, rz, psi, 1 if psi >= 0 else -1))
            
    return points
