import math
from quantum_chem_universe.config.physics_constants import A_0
from quantum_chem_universe.core.math_utils import legendre_polynomial, laguerre_polynomial, factorial

def cartesian_to_spherical(x, y, z):
    """Converts 3D Cartesian coordinates (x, y, z) to Spherical coordinates (r, theta, phi)."""
    r = math.sqrt(x**2 + y**2 + z**2)
    if r < 1e-12:
        return 0.0, 0.0, 0.0
    
    # theta in [0, pi]
    theta = math.acos(max(-1.0, min(1.0, z / r)))
    # phi in [-pi, pi]
    phi = math.atan2(y, x)
    
    return r, theta, phi

def radial_wave_function(n, l, r):
    """Computes the Hydrogenic Radial Wave Function R_{n,l}(r)."""
    if l >= n:
        return 0.0
        
    # Scale distance variable
    rho = (2.0 * r) / (n * A_0)
    
    # 1. Analytical Normalization Constant
    num = factorial(n - l - 1)
    denom = 2.0 * n * factorial(n + l)
    
    # Factor (2 / (n * a_0))^3
    scale_factor = (2.0 / (n * A_0)) ** 3
    
    norm = math.sqrt(scale_factor * (num / denom))
    
    # 2. Associated Laguerre component L_{n-l-1}^{2l+1}(rho)
    k = n - l - 1
    alpha = 2 * l + 1
    lag = laguerre_polynomial(k, alpha, rho)
    
    # 3. Complete Radial Component
    return norm * math.exp(-r / (n * A_0)) * (rho ** l) * lag

def spherical_harmonic_real(l, m, theta, phi):
    """Computes the Real Spherical Harmonics Y_l^m(theta, phi) for spatial chemistry orientations."""
    abs_m = abs(m)
    if abs_m > l:
        return 0.0
        
    # 1. Normalization factor N_{l,m}
    num = factorial(l - abs_m)
    denom = factorial(l + abs_m)
    
    norm = math.sqrt(((2 * l + 1) / (4.0 * math.pi)) * (num / denom))
    
    # 2. Associated Legendre P_l^m(cos theta)
    x = math.cos(theta)
    legendre = legendre_polynomial(l, abs_m, x)
    
    # 3. Real spatial transformation
    if m == 0:
        return norm * legendre
    elif m > 0:
        return math.sqrt(2.0) * norm * legendre * math.cos(m * phi)
    else: # m < 0
        return math.sqrt(2.0) * norm * legendre * math.sin(abs_m * phi)

def spatial_wave_function(n, l, m, x, y, z):
    """Evaluates the full spatial Schrödinger wave equation Psi_{n,l,m}(x, y, z)."""
    r, theta, phi = cartesian_to_spherical(x, y, z)
    
    r_val = radial_wave_function(n, l, r)
    y_val = spherical_harmonic_real(l, m, theta, phi)
    
    return r_val * y_val
