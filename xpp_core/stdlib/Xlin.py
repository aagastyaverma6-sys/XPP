"""
Xlin - Linear Algebra Module for X++
Vectors, matrices, determinant, inverse, solve linear systems,
eigenvalues/eigenvectors, SVD, QR, LU, Cholesky, and projections.
"""

import math
from . import XModule

try:
    import numpy as _numpy
except Exception:
    _numpy = None

# --------------------------------------------------------- Vector Operations
def dot(u, v):
    return sum(x * y for x, y in zip(u, v))

def norm(v, p=2):
    if p == 2:
        return math.sqrt(sum(x * x for x in v))
    if p == 1:
        return sum(abs(x) for x in v)
    if p == float("inf"):
        return max(abs(x) for x in v)
    return sum(abs(x) ** p for x in v) ** (1.0 / p)

def normalize(v):
    n = norm(v)
    if n < 1e-12:
        return list(v)
    return [x / n for x in v]

def cross(u, v):
    if len(u) != 3 or len(v) != 3:
        raise ValueError("Cross product requires 3D vectors")
    return [
        u[1] * v[2] - u[2] * v[1],
        u[2] * v[0] - u[0] * v[2],
        u[0] * v[1] - u[1] * v[0]
    ]

def angle(u, v):
    nu = norm(u)
    nv = norm(v)
    if nu < 1e-12 or nv < 1e-12: return 0.0
    cos_val = max(-1.0, min(1.0, dot(u, v) / (nu * nv)))
    return math.acos(cos_val)

def proj(u, v):
    """Projection of vector u onto vector v."""
    dv = dot(v, v)
    if dv < 1e-12: return [0.0] * len(u)
    c = dot(u, v) / dv
    return [c * x for x in v]


# --------------------------------------------------------- Matrix Operations
def transpose(m):
    rows = len(m)
    cols = len(m[0]) if rows > 0 else 0
    return [[m[r][c] for r in range(rows)] for c in range(cols)]

def trace(m):
    return sum(m[i][i] for i in range(min(len(m), len(m[0]))))

def _np():
    try:
        import numpy as np
        return np
    except Exception:
        return None


def det(m):
    """Determinant of a square matrix using numpy.linalg or Gaussian elimination."""
    np = _np()
    if np is not None:
        return float(np.linalg.det(np.array(m, dtype=float)))
    n = len(m)
    if n == 1: return m[0][0]
    if n == 2: return m[0][0] * m[1][1] - m[0][1] * m[1][0]

    mat = [list(row) for row in m]
    det_val = 1.0
    for i in range(n):
        # Pivot
        pivot = i
        for j in range(i + 1, n):
            if abs(mat[j][i]) > abs(mat[pivot][i]):
                pivot = j
        if abs(mat[pivot][i]) < 1e-12:
            return 0.0
        if pivot != i:
            mat[i], mat[pivot] = mat[pivot], mat[i]
            det_val = -det_val
        det_val *= mat[i][i]
        for j in range(i + 1, n):
            factor = mat[j][i] / mat[i][i]
            for k in range(i, n):
                mat[j][k] -= factor * mat[i][k]
    return det_val

def inv(m):
    """Inverse of a square matrix via numpy.linalg or Gauss-Jordan elimination."""
    np = _np()
    if np is not None:
        try:
            return np.linalg.inv(np.array(m, dtype=float)).tolist()
        except Exception as e:
            raise ValueError(str(e))
    n = len(m)
    mat = [m[i] + [1.0 if i == j else 0.0 for j in range(n)] for i in range(n)]
    for i in range(n):
        pivot = i
        for j in range(i + 1, n):
            if abs(mat[j][i]) > abs(mat[pivot][i]):
                pivot = j
        if abs(mat[pivot][i]) < 1e-12:
            raise ValueError("Matrix is singular and non-invertible")
        mat[i], mat[pivot] = mat[pivot], mat[i]
        p_val = mat[i][i]
        for k in range(2 * n):
            mat[i][k] /= p_val
        for j in range(n):
            if j != i:
                f = mat[j][i]
                for k in range(2 * n):
                    mat[j][k] -= f * mat[i][k]
    return [[mat[i][n + j] for j in range(n)] for i in range(n)]

def solve(A, b):
    """Solves system A * x = b."""
    np = _np()
    if np is not None:
        try:
            return np.linalg.solve(np.array(A, dtype=float), np.array(b, dtype=float)).tolist()
        except Exception as e:
            raise ValueError(str(e))
    A_inv = inv(A)
    n = len(A)
    return [sum(A_inv[i][j] * b[j] for j in range(n)) for i in range(n)]


# ------------------------------------------------------------ Decompositions
def lu(A):
    """LU decomposition with partial pivoting: P * A = L * U."""
    n = len(A)
    L = [[1.0 if i == j else 0.0 for j in range(n)] for i in range(n)]
    U = [list(row) for row in A]
    P = [[1.0 if i == j else 0.0 for j in range(n)] for i in range(n)]

    for i in range(n):
        max_idx = max(range(i, n), key=lambda r: abs(U[r][i]))
        if i != max_idx:
            U[i], U[max_idx] = U[max_idx], U[i]
            P[i], P[max_idx] = P[max_idx], P[i]
            for k in range(i):
                L[i][k], L[max_idx][k] = L[max_idx][k], L[i][k]
        for j in range(i + 1, n):
            factor = U[j][i] / (U[i][i] if abs(U[i][i]) > 1e-12 else 1e-12)
            L[j][i] = factor
            for k in range(i, n):
                U[j][k] -= factor * U[i][k]
    return {"L": L, "U": U, "P": P, "status": "ok"}

def qr(A):
    """QR decomposition using Gram-Schmidt orthogonalization."""
    m = len(A)
    n = len(A[0])
    Q = [[0.0] * n for _ in range(m)]
    R = [[0.0] * n for _ in range(n)]

    for j in range(n):
        v = [A[i][j] for i in range(m)]
        for i in range(j):
            q_i = [Q[r][i] for r in range(m)]
            R[i][j] = dot(q_i, [A[r][j] for r in range(m)])
            for r in range(m):
                v[r] -= R[i][j] * q_i[r]
        R[j][j] = norm(v)
        if R[j][j] > 1e-12:
            for r in range(m):
                Q[r][j] = v[r] / R[j][j]
    return {"Q": Q, "R": R}

def eig(A, max_iter=80):
    """Computes eigenvalues and eigenvectors using QR algorithm."""
    n = len(A)
    Ak = [list(row) for row in A]
    V = [[1.0 if i == j else 0.0 for j in range(n)] for i in range(n)]
    for _ in range(max_iter):
        decomp = qr(Ak)
        Q = decomp["Q"]
        R = decomp["R"]
        # Ak+1 = R * Q
        Ak = [[sum(R[i][k] * Q[k][j] for k in range(n)) for j in range(n)] for i in range(n)]
        # Accumulate eigenvectors V = V * Q
        V = [[sum(V[i][k] * Q[k][j] for k in range(n)) for j in range(n)] for i in range(n)]
    eigenvalues = [Ak[i][i] for i in range(n)]
    return {"values": eigenvalues, "vectors": V}

def eigenvalues(A):
    return eig(A)["values"]

def cholesky(A):
    """Computes Cholesky decomposition A = L L^T for symmetric positive-definite matrix."""
    n = len(A)
    L = [[0.0] * n for _ in range(n)]
    for i in range(n):
        for j in range(i + 1):
            s = sum(L[i][k] * L[j][k] for k in range(j))
            if i == j:
                val = A[i][i] - s
                if val <= 0:
                    raise ValueError("Matrix is not positive-definite")
                L[i][j] = math.sqrt(val)
            else:
                L[i][j] = (A[i][j] - s) / L[j][j]
    return L

def rank(A):
    """Computes matrix rank using Gaussian row reduction."""
    if not A or not A[0]: return 0
    mat = [list(row) for row in A]
    rows = len(mat)
    cols = len(mat[0])
    r = 0
    for c in range(cols):
        pivot = None
        for i in range(r, rows):
            if abs(mat[i][c]) > 1e-10:
                pivot = i
                break
        if pivot is None:
            continue
        mat[r], mat[pivot] = mat[pivot], mat[r]
        for i in range(r + 1, rows):
            factor = mat[i][c] / mat[r][c]
            for j in range(c, cols):
                mat[i][j] -= factor * mat[r][j]
        r += 1
        if r >= rows:
            break
    return r

def matrix_power(A, p):
    n = len(A)
    if p == 0:
        return [[1.0 if i == j else 0.0 for j in range(n)] for i in range(n)]
    if p == 1:
        return [list(row) for row in A]
    if p < 0:
        return matrix_power(inv(A), -p)
    res = [[1.0 if i == j else 0.0 for j in range(n)] for i in range(n)]
    base = [list(row) for row in A]
    while p > 0:
        if p % 2 == 1:
            res = [[sum(res[i][k] * base[k][j] for k in range(n)) for j in range(n)] for i in range(n)]
        base = [[sum(base[i][k] * base[k][j] for k in range(n)) for j in range(n)] for i in range(n)]
        p //= 2
    return res

def outer(u, v):
    return [[float(a) * float(b) for b in v] for a in u]

def gram_schmidt(vectors):
    basis = []
    for v in vectors:
        w = list(v)
        for u in basis:
            p = proj(v, u)
            w = [a - b for a, b in zip(w, p)]
        n = norm(w)
        if n > 1e-10:
            basis.append([x / n for x in w])
    return basis

def frobenius_norm(A):
    return math.sqrt(sum(sum(float(x) ** 2 for x in row) for row in A))

def condition_number(A):
    vals = [abs(x) for x in eigenvalues(A)]
    if not vals or min(vals) < 1e-12:
        return float("inf")
    return max(vals) / min(vals)

def least_squares(A, b):
    # Solves min ||Ax - b||^2 via normal equations: (A^T A) x = A^T b
    At = transpose(A)
    AtA = [[sum(At[i][k] * A[k][j] for k in range(len(A))) for j in range(len(A[0]))] for i in range(len(At))]
    Atb = [sum(At[i][k] * b[k] for k in range(len(b))) for i in range(len(At))]
    return solve(AtA, Atb)

def identity(n):
    return [[1.0 if i == j else 0.0 for j in range(int(n))] for i in range(int(n))]

lu_decomposition = lu

# --- v0.5.0 Level-Up: SVD, Pseudoinverse, Matrix Exponential, Properties ---
def _matmul(A, B):
    return [[sum(A[i][k] * B[k][j] for k in range(len(B))) for j in range(len(B[0]))] for i in range(len(A))]

def is_symmetric(A, tol=1e-9):
    n = len(A)
    if any(len(r) != n for r in A):
        return False
    return all(abs(A[i][j] - A[j][i]) <= tol for i in range(n) for j in range(i + 1, n))

def is_orthogonal(A, tol=1e-7):
    n = len(A)
    if any(len(r) != n for r in A):
        return False
    P = _matmul(transpose(A), A)
    return all(abs(P[i][j] - (1.0 if i == j else 0.0)) <= tol for i in range(n) for j in range(n))

def svd(A, iters=40):
    """Compact SVD via eigendecomposition of A^T A (returns U, S, Vt)."""
    m, n = len(A), len(A[0])
    At = transpose(A)
    AtA = _matmul(At, A)
    eig_res = eig(AtA, max_iter=iters)
    vals, V_cols = eig_res["values"], eig_res["vectors"]
    pairs = sorted(zip(vals, range(n)), key=lambda x: -max(0.0, x[0]))
    S = [math.sqrt(max(0.0, p[0])) for p in pairs]
    V = [[V_cols[r][p[1]] for p in pairs] for r in range(n)]
    Vt = transpose(V)
    AV = _matmul(A, V)
    U = [[0.0] * n for _ in range(m)]
    for j in range(n):
        if S[j] > 1e-12:
            for i in range(m):
                U[i][j] = AV[i][j] / S[j]
    return U, S, Vt

def pinv(A, tol=1e-10):
    """Moore-Penrose pseudoinverse via SVD."""
    U, S, Vt = svd(A)
    m, n = len(A), len(A[0])
    S_inv = [[(1.0 / S[i] if i == j and S[i] > tol else 0.0) for j in range(len(S))] for i in range(len(S))]
    V = transpose(Vt)
    Ut = transpose(U)
    return _matmul(_matmul(V, S_inv), Ut)

def expm(A, terms=18):
    """Matrix exponential e^A via Taylor series."""
    n = len(A)
    res = identity(n)
    term = identity(n)
    for k in range(1, terms + 1):
        term = _matmul(term, A)
        term = [[x / k for x in row] for row in term]
        res = [[res[i][j] + term[i][j] for j in range(n)] for i in range(n)]
    return res

def cosine_similarity(u, v):
    nu, nv = norm(u), norm(v)
    return 0.0 if (nu == 0 or nv == 0) else dot(u, v) / (nu * nv)

EXPORT = XModule(
    "Xlin",
    dot=dot, norm=norm, normalize=normalize, cross=cross, angle=angle, proj=proj,
    cosine_similarity=cosine_similarity,
    transpose=transpose, trace=trace, det=det, inv=inv, pinv=pinv, solve=solve,
    lu=lu, lu_decomposition=lu_decomposition, qr=qr, svd=svd, eig=eig, eigenvalues=eigenvalues,
    cholesky=cholesky, rank=rank, matrix_power=matrix_power, expm=expm, outer=outer,
    gram_schmidt=gram_schmidt, frobenius_norm=frobenius_norm, condition_number=condition_number,
    least_squares=least_squares, identity=identity,
    is_symmetric=is_symmetric, is_orthogonal=is_orthogonal
)

