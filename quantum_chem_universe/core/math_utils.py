import math

def factorial(n):
    if n <= 1:
        return 1
    ans = 1
    for i in range(2, n + 1):
        ans *= i
    return ans

def double_factorial(n):
    if n <= 1:
        return 1
    ans = 1
    for i in range(n, 0, -2):
        ans *= i
    return ans

def binom(n, k):
    if k < 0 or k > n:
        return 0
    return factorial(n) // (factorial(k) * factorial(n - k))

def legendre_polynomial(l, m, x):
    """Computes the Associated Legendre Polynomial P_l^m(x) analytically using recurrence relations."""
    abs_m = abs(m)
    if abs_m > l:
        return 0.0

    # 1. Base case P_m^m(x)
    pmm = 1.0
    if abs_m > 0:
        somx2 = math.sqrt((1.0 - x) * (1.0 + x))
        fact = 1.0
        for i in range(1, abs_m + 1):
            pmm *= -fact * somx2
            fact += 2.0

    if l == abs_m:
        val = pmm
    else:
        # 2. Case P_{m+1}^m(x)
        pmmp1 = x * (2 * abs_m + 1) * pmm
        if l == abs_m + 1:
            val = pmmp1
        else:
            # 3. Recurrence for l > m+1
            pll = 0.0
            for ll in range(abs_m + 2, l + 1):
                pll = (x * (2 * ll - 1) * pmmp1 - (ll + abs_m - 1) * pmm) / (ll - abs_m)
                pmm = pmmp1
                pmmp1 = pll
            val = pll

    # 4. Handle negative m parity mapping
    if m < 0:
        factor = ((-1) ** abs_m) * (factorial(l - abs_m) / factorial(l + abs_m))
        val *= factor

    return val

def laguerre_polynomial(k, alpha, x):
    """Computes the Associated Laguerre Polynomial L_k^alpha(x) analytically using recurrence relations."""
    if k < 0:
        return 0.0
        
    # 1. Base case L_0^alpha(x) = 1
    l0 = 1.0
    if k == 0:
        return l0
        
    # 2. Case L_1^alpha(x) = 1 + alpha - x
    l1 = 1.0 + alpha - x
    if k == 1:
        return l1
        
    # 3. Recurrence for k >= 2
    lk = 0.0
    for ki in range(2, k + 1):
        lk = ((2.0 * ki - 1.0 + alpha - x) * l1 - (ki - 1.0 + alpha) * l0) / ki
        l0 = l1
        l1 = lk
        
    return lk
