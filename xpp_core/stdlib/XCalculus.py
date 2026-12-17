"""
XCalculus - Complete Calculus Suite for X++
Limits, derivatives, partial derivatives, Jacobian, Hessian,
single/double/triple integrals, gradient, divergence, curl, and Laplacian.
"""

import math
from . import XModule

try:
    import sympy as _sympy
except Exception:
    _sympy = None

# -------------------------------------------------------------------- Limits
def limit(fn, x0, direction="both", h=1e-7):
    """Calculates limit of fn(x) as x -> x0."""
    if direction == "left":
        return fn(x0 - h)
    elif direction == "right":
        return fn(x0 + h)
    else:
        left = fn(x0 - h)
        right = fn(x0 + h)
        if abs(left - right) < 1e-4:
            return 0.5 * (left + right)
        return float("nan")


# --------------------------------------------------------------- Derivatives
def derivative(fn, x, order=1, h=1e-5):
    """Computes nth order derivative using central finite differences."""
    if order == 1:
        return (fn(x + h) - fn(x - h)) / (2 * h)
    elif order == 2:
        return (fn(x + h) - 2 * fn(x) + fn(x - h)) / (h * h)
    elif order == 3:
        return (fn(x + 2*h) - 2*fn(x + h) + 2*fn(x - h) - fn(x - 2*h)) / (2 * h**3)
    else:
        # Recursive approximation
        return (derivative(fn, x + h, order - 1, h) - derivative(fn, x - h, order - 1, h)) / (2 * h)


def partial_derivative(fn, point, var_idx, h=1e-5):
    """Partial derivative with respect to point[var_idx]."""
    pt_fwd = list(point)
    pt_bwd = list(point)
    pt_fwd[var_idx] += h
    pt_bwd[var_idx] -= h
    return (fn(pt_fwd) - fn(pt_bwd)) / (2 * h)


def jacobian(fn_vec, point, h=1e-5):
    """Computes Jacobian matrix for a vector-valued function."""
    m = len(fn_vec)
    n = len(point)
    J = []
    for i in range(m):
        row = []
        for j in range(n):
            row.append(partial_derivative(fn_vec[i], point, j, h))
        J.append(row)
    return J


def hessian(scalar_fn, point, h=1e-4):
    """Computes Hessian matrix of second-order partial derivatives."""
    n = len(point)
    H = []
    for i in range(n):
        row = []
        for j in range(n):
            if i == j:
                pt_p = list(point); pt_p[i] += h
                pt_m = list(point); pt_m[i] -= h
                d2 = (scalar_fn(pt_p) - 2 * scalar_fn(point) + scalar_fn(pt_m)) / (h * h)
            else:
                pt_pp = list(point); pt_pp[i] += h; pt_pp[j] += h
                pt_pm = list(point); pt_pp[i] += h; pt_pm[j] -= h
                pt_mp = list(point); pt_mp[i] -= h; pt_mp[j] += h
                pt_mm = list(point); pt_mm[i] -= h; pt_mm[j] -= h
                d2 = (scalar_fn(pt_pp) - scalar_fn(pt_pm) - scalar_fn(pt_mp) + scalar_fn(pt_mm)) / (4 * h * h)
            row.append(d2)
        H.append(row)
    return H


# ----------------------------------------------------------------- Integrals
def integrate(fn, a, b, n=1000):
    """Definite integral using Simpson's rule."""
    if n % 2 == 1: n += 1
    h = (b - a) / n
    s = fn(a) + fn(b)
    for i in range(1, n):
        x = a + i * h
        s += 4 * fn(x) if i % 2 == 1 else 2 * fn(x)
    return s * h / 3.0


def double_integral(fn, x_bounds, y_bounds, nx=50, ny=50):
    """Double integral over 2D rectangular region."""
    x0, x1 = x_bounds
    y0, y1 = y_bounds
    hx = (x1 - x0) / nx
    hy = (y1 - y0) / ny
    total = 0.0
    for i in range(nx):
        x = x0 + (i + 0.5) * hx
        for j in range(ny):
            y = y0 + (j + 0.5) * hy
            total += fn(x, y)
    return total * hx * hy


def triple_integral(fn, x_bounds, y_bounds, z_bounds, nx=20, ny=20, nz=20):
    """Triple integral over 3D volume."""
    x0, x1 = x_bounds
    y0, y1 = y_bounds
    z0, z1 = z_bounds
    hx = (x1 - x0) / nx
    hy = (y1 - y0) / ny
    hz = (z1 - z0) / nz
    total = 0.0
    for i in range(nx):
        x = x0 + (i + 0.5) * hx
        for j in range(ny):
            y = y0 + (j + 0.5) * hy
            for k in range(nz):
                z = z0 + (k + 0.5) * hz
                total += fn(x, y, z)
    return total * hx * hy * hz


# ---------------------------------------------------------- Vector Calculus
def gradient(scalar_fn, point, h=1e-5):
    """Gradient vector ∇f(point)."""
    return [partial_derivative(scalar_fn, point, i, h) for i in range(len(point))]


def divergence(vector_fn, point, h=1e-5):
    """Divergence ∇ · F(point)."""
    n = len(point)
    div = 0.0
    for i in range(n):
        # Component i of F
        f_i = lambda pt: vector_fn(pt)[i]
        div += partial_derivative(f_i, point, i, h)
    return div


def curl(vector_3d_fn, point, h=1e-5):
    """Curl ∇ × F(point) in 3D."""
    F1 = lambda pt: vector_3d_fn(pt)[0]
    F2 = lambda pt: vector_3d_fn(pt)[1]
    F3 = lambda pt: vector_3d_fn(pt)[2]

    dF3_dy = partial_derivative(F3, point, 1, h)
    dF2_dz = partial_derivative(F2, point, 2, h)
    dF1_dz = partial_derivative(F1, point, 2, h)
    dF3_dx = partial_derivative(F3, point, 0, h)
    dF2_dx = partial_derivative(F2, point, 0, h)
    dF1_dy = partial_derivative(F1, point, 1, h)

    return [
        dF3_dy - dF2_dz,
        dF1_dz - dF3_dx,
        dF2_dx - dF1_dy
    ]


def laplacian(scalar_fn, point, h=1e-4):
    """Laplacian ∇²f(point) = ∇ · ∇f."""
    H = hessian(scalar_fn, point, h)
    return sum(H[i][i] for i in range(len(point)))


def directional_derivative(scalar_fn, point, direction, h=1e-5):
    """Directional derivative in direction vector."""
    grad = gradient(scalar_fn, point, h)
    d_norm = math.sqrt(sum(d * d for d in direction))
    if d_norm < 1e-12: return 0.0
    u = [d / d_norm for d in direction]
    return sum(g * ui for g, ui in zip(grad, u))


def integrate_trapezoid(fn, a, b, n=100):
    """Numerical definite integration via trapezoid rule."""
    h = (b - a) / n
    s = 0.5 * (fn(a) + fn(b))
    for i in range(1, n):
        s += fn(a + i * h)
    return s * h


def integrate_simpson(fn, a, b, n=100):
    """Numerical definite integration via Simpson's rule."""
    if n % 2 == 1: n += 1
    h = (b - a) / n
    s = fn(a) + fn(b)
    for i in range(1, n):
        x = a + i * h
        s += 4 * fn(x) if i % 2 == 1 else 2 * fn(x)
    return s * h / 3.0


def tangent_line(fn, x0, h=1e-5):
    """Returns a lambda representing the tangent line equation y = f'(x0)*(x - x0) + f(x0)."""
    slope = derivative(fn, x0, 1, h)
    y0 = fn(x0)
    return lambda x: slope * (x - x0) + y0

def normal_line(fn, x0, h=1e-5):
    """Returns a lambda representing the normal line equation y = (-1/f'(x0))*(x - x0) + f(x0)."""
    slope = derivative(fn, x0, 1, h)
    y0 = fn(x0)
    if abs(slope) < 1e-12:
        return lambda x: y0
    perp_slope = -1.0 / slope
    return lambda x: perp_slope * (x - x0) + y0

def critical_points_1d(fn, a, b, steps=1000, tol=1e-5):
    """Finds points in [a, b] where f'(x) = 0."""
    pts = []
    dx = (b - a) / steps
    prev_d = derivative(fn, a)
    for i in range(1, steps + 1):
        x = a + i * dx
        d = derivative(fn, x)
        if abs(d) < tol:
            pts.append(round(x, 5))
        elif prev_d * d < 0:
            # Root bracketed, simple bisection
            x_left, x_right = x - dx, x
            for _ in range(25):
                mid = 0.5 * (x_left + x_right)
                if abs(derivative(fn, mid)) < tol:
                    pts.append(round(mid, 5))
                    break
                if derivative(fn, x_left) * derivative(fn, mid) <= 0:
                    x_right = mid
                else:
                    x_left = mid
            else:
                pts.append(round(0.5 * (x_left + x_right), 5))
        prev_d = d
    # Deduplicate
    unique = []
    for p in pts:
        if not any(abs(p - u) < 1e-3 for u in unique):
            unique.append(p)
    return unique

def arc_length(fn, a, b, n=500):
    """Computes arc length of curve y = f(x) from a to b: ∫ √(1 + (f'(x))²) dx."""
    integrand = lambda x: math.sqrt(1.0 + derivative(fn, x)**2)
    return integrate_simpson(integrand, a, b, n)

def surface_area_revolution(fn, a, b, n=500):
    """Surface area of revolution around x-axis: 2π ∫ |f(x)| √(1 + (f'(x))²) dx."""
    integrand = lambda x: 2.0 * math.pi * abs(fn(x)) * math.sqrt(1.0 + derivative(fn, x)**2)
    return integrate_simpson(integrand, a, b, n)

def monte_carlo_integral(fn, a, b, samples=10000):
    """Estimates 1D definite integral via Monte Carlo sampling."""
    import random
    total = sum(fn(random.uniform(a, b)) for _ in range(samples))
    return (b - a) * (total / samples)

# --- v0.5.0 Level-Up: Romberg, Gauss-Legendre, Vector ODE, 1D Heat PDE & Curvature ---
def romberg(fn, a, b, max_steps=6):
    R = [[0.0] * (max_steps + 1) for _ in range(max_steps + 1)]
    h = b - a
    R[0][0] = 0.5 * h * (fn(a) + fn(b))
    for i in range(1, max_steps + 1):
        h *= 0.5
        total = sum(fn(a + (2 * k - 1) * h) for k in range(1, 2 ** (i - 1) + 1))
        R[i][0] = 0.5 * R[i - 1][0] + h * total
        for j in range(1, i + 1):
            R[i][j] = R[i][j - 1] + (R[i][j - 1] - R[i - 1][j - 1]) / (4 ** j - 1)
    return R[max_steps][max_steps]

def gauss_legendre(fn, a, b):
    """5-point Gauss-Legendre quadrature on [a, b]."""
    nodes = [-0.906179845938664, -0.5384693101056831, 0.0, 0.5384693101056831, 0.906179845938664]
    weights = [0.2369268850561891, 0.4786286704993665, 0.5688888888888889, 0.4786286704993665, 0.2369268850561891]
    mid = 0.5 * (a + b)
    half = 0.5 * (b - a)
    return half * sum(w * fn(mid + half * x) for x, w in zip(nodes, weights))

def ode_rk4_system(f, y0, t0, t1, steps=100):
    """Solve dy/dt = f(t, y) for vector y using 4th-order Runge-Kutta."""
    h = (t1 - t0) / steps
    t = t0
    y = [float(v) for v in y0]
    traj = [(t, list(y))]
    for _ in range(steps):
        k1 = f(t, y)
        k2 = f(t + 0.5 * h, [yi + 0.5 * h * k1i for yi, k1i in zip(y, k1)])
        k3 = f(t + 0.5 * h, [yi + 0.5 * h * k2i for yi, k2i in zip(y, k2)])
        k4 = f(t + h, [yi + h * k3i for yi, k3i in zip(y, k3)])
        y = [yi + (h / 6.0) * (k1i + 2 * k2i + 2 * k3i + k4i) for yi, k1i, k2i, k3i, k4i in zip(y, k1, k2, k3, k4)]
        t += h
        traj.append((t, list(y)))
    return traj

def pde_heat_1d(u0, alpha=0.1, dx=0.1, dt=0.01, steps=50):
    """Explicit FTCS solver for 1D heat equation u_t = alpha * u_xx with fixed endpoints."""
    u = [float(v) for v in u0]
    r = alpha * dt / (dx * dx)
    for _ in range(steps):
        nxt = list(u)
        for i in range(1, len(u) - 1):
            nxt[i] = u[i] + r * (u[i + 1] - 2.0 * u[i] + u[i - 1])
        u = nxt
    return u

def curvature(fn, x, h=1e-4):
    """Unsigned curvature |f''(x)| / (1 + f'(x)^2)^(3/2)."""
    fp = derivative(fn, x, h)
    fpp = (fn(x + h) - 2.0 * fn(x) + fn(x - h)) / (h * h)
    return abs(fpp) / ((1.0 + fp * fp) ** 1.5)

EXPORT = XModule(
    "XCalculus",
    limit=limit,
    derivative=derivative, partial_derivative=partial_derivative,
    jacobian=jacobian, hessian=hessian,
    integrate=integrate, integrate_trapezoid=integrate_trapezoid, integrate_simpson=integrate_simpson,
    romberg=romberg, gauss_legendre=gauss_legendre,
    double_integral=double_integral, triple_integral=triple_integral,
    gradient=gradient, divergence=divergence, curl=curl, laplacian=laplacian,
    directional_derivative=directional_derivative,
    tangent_line=tangent_line, normal_line=normal_line, critical_points_1d=critical_points_1d,
    arc_length=arc_length, surface_area_revolution=surface_area_revolution, monte_carlo_integral=monte_carlo_integral,
    ode_rk4_system=ode_rk4_system, pde_heat_1d=pde_heat_1d, curvature=curvature
)

