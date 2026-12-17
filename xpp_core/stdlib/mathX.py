"""
mathX - Complete Mathematical Operations Module for X++
Includes arithmetic, trigonometry, calculus helpers, combinatorics, statistics, and constants.
"""

import math
from . import XModule

# Constants
pi = math.pi
e = math.e
tau = math.tau
phi = 1.61803398874989484820
inf = float("inf")
nan = float("nan")

# Basic & Advanced Arithmetic
def abs_val(x):
    return abs(x)

def sqrt(x):
    return math.sqrt(x)

def cbrt(x):
    return math.cbrt(x) if hasattr(math, "cbrt") else (x ** (1.0 / 3.0) if x >= 0 else -((-x) ** (1.0 / 3.0)))

def pow_val(x, y):
    return math.pow(x, y)

def exp(x):
    return math.exp(x)

def exp2(x):
    return math.pow(2, x)

def expm1(x):
    return math.expm1(x)

def log(x, base=None):
    if base is None:
        return math.log(x)
    return math.log(x, base)

def log2(x):
    return math.log2(x)

def log10(x):
    return math.log10(x)

def log1p(x):
    return math.log1p(x)

def floor(x):
    return math.floor(x)

def ceil(x):
    return math.ceil(x)

def round_val(x, n=0):
    return round(x, n) if n != 0 else round(x)

def trunc(x):
    return math.trunc(x)

def sgn(x):
    if x > 0: return 1
    if x < 0: return -1
    return 0

def clamp(x, lo, hi):
    return max(lo, min(hi, x))

def lerp(a, b, t):
    return a + (b - a) * t

# Combinatorics & Number Theory
def factorial(n):
    return math.factorial(int(n))

def gcd(a, b):
    return math.gcd(int(a), int(b))

def lcm(a, b):
    a, b = int(a), int(b)
    return abs(a * b) // math.gcd(a, b) if a and b else 0

def comb(n, k):
    return math.comb(int(n), int(k))

def perm(n, k=None):
    return math.perm(int(n), int(k)) if k is not None else math.factorial(int(n))

def is_prime(n):
    n = int(n)
    if n < 2: return False
    if n in (2, 3): return True
    if n % 2 == 0 or n % 3 == 0: return False
    i = 5
    while i * i <= n:
        if n % i == 0 or n % (i + 2) == 0: return False
        i += 6
    return True

def primes_up_to(limit):
    limit = int(limit)
    if limit < 2: return []
    sieve = [True] * (limit + 1)
    sieve[0] = sieve[1] = False
    for i in range(2, int(limit**0.5) + 1):
        if sieve[i]:
            for j in range(i*i, limit + 1, i):
                sieve[j] = False
    return [i for i, is_p in enumerate(sieve) if is_p]

# Trigonometry
def sin(x): return math.sin(x)
def cos(x): return math.cos(x)
def tan(x): return math.tan(x)
def asin(x): return math.asin(x)
def acos(x): return math.acos(x)
def atan(x): return math.atan(x)
def atan2(y, x): return math.atan2(y, x)
def sinh(x): return math.sinh(x)
def cosh(x): return math.cosh(x)
def tanh(x): return math.tanh(x)
def asinh(x): return math.asinh(x)
def acosh(x): return math.acosh(x)
def atanh(x): return math.atanh(x)
def deg2rad(deg): return math.radians(deg)
def rad2deg(rad): return math.degrees(rad)
def hypot(x, y): return math.hypot(x, y)

# Statistics & Special
def mean(lst):
    return sum(lst) / len(lst) if lst else 0.0

def median(lst):
    if not lst: return 0.0
    s = sorted(lst)
    n = len(s)
    mid = n // 2
    if n % 2 == 1:
        return s[mid]
    return (s[mid - 1] + s[mid]) / 2.0

def variance(lst):
    if len(lst) < 2: return 0.0
    m = mean(lst)
    return sum((x - m) ** 2 for x in lst) / (len(lst) - 1)

def stdev(lst):
    return math.sqrt(variance(lst))

def erf(x): return math.erf(x)
def erfc(x): return math.erfc(x)
def gamma(x): return math.gamma(x)
def lgamma(x): return math.lgamma(x)

# Advanced Number Theory & Helpers
def prime_factors(n):
    n = int(n)
    factors = []
    d = 2
    while d * d <= n:
        while n % d == 0:
            factors.append(d)
            n //= d
        d += 1
    if n > 1:
        factors.append(n)
    return factors

def next_prime(n):
    n = int(n) + 1
    if n <= 2: return 2
    while not is_prime(n):
        n += 1
    return n

def is_power_of_two(n):
    n = int(n)
    return n > 0 and (n & (n - 1)) == 0

def mod_pow(base, exp, mod):
    return pow(int(base), int(exp), int(mod))

def mod_inv(a, m):
    a, m = int(a), int(m)
    def egcd(a, b):
        if a == 0: return b, 0, 1
        g, y, x = egcd(b % a, a)
        return g, x - (b // a) * y, y
    g, x, _ = egcd(a % m, m)
    if g != 1:
        raise ValueError(f"Modular inverse does not exist for {a} mod {m}")
    return (x % m + m) % m

def fib(n):
    n = int(n)
    if n <= 0: return 0
    if n == 1: return 1
    a, b = 0, 1
    for _ in range(2, n + 1):
        a, b = b, a + b
    return b

# Activation & ML Functions
def sigmoid(x):
    return 1.0 / (1.0 + math.exp(-clamp(x, -500, 500)))

def relu(x):
    return max(0.0, float(x))

def leaky_relu(x, alpha=0.01):
    return float(x) if x > 0 else float(x) * alpha

def softmax(lst):
    if not lst: return []
    max_val = max(lst)
    exps = [math.exp(clamp(x - max_val, -500, 500)) for x in lst]
    s = sum(exps)
    return [e / s for e in exps]

# Advanced Statistics & Metrics
def percentile(lst, p):
    if not lst: return 0.0
    s = sorted(lst)
    p = clamp(p, 0.0, 100.0)
    k = (len(s) - 1) * (p / 100.0)
    f = math.floor(k)
    c = math.ceil(k)
    if f == c: return float(s[int(k)])
    return s[int(f)] * (c - k) + s[int(c)] * (k - f)

def iqr(lst):
    return percentile(lst, 75) - percentile(lst, 25)

def covariance(x, y):
    if len(x) != len(y) or len(x) < 2: return 0.0
    mx = mean(x)
    my = mean(y)
    return sum((a - mx) * (b - my) for a, b in zip(x, y)) / (len(x) - 1)

def correlation(x, y):
    sx = stdev(x)
    sy = stdev(y)
    if sx == 0.0 or sy == 0.0: return 0.0
    return covariance(x, y) / (sx * sy)

def zscore(lst):
    m = mean(lst)
    s = stdev(lst)
    if s == 0.0: return [0.0] * len(lst)
    return [(x - m) / s for x in lst]

def dist_euclidean(p1, p2):
    return math.sqrt(sum((float(a) - float(b)) ** 2 for a, b in zip(p1, p2)))

def dist_manhattan(p1, p2):
    return sum(abs(float(a) - float(b)) for a, b in zip(p1, p2))

def norm(vec, p=2):
    if p == 2: return math.sqrt(sum(float(x) ** 2 for x in vec))
    if p == 1: return sum(abs(float(x)) for x in vec)
    if p == float("inf"): return max(abs(float(x)) for x in vec)
    return sum(abs(float(x)) ** p for x in vec) ** (1.0 / p)

def sign(x):
    return sgn(x)

def frac(x):
    return float(x) - math.floor(float(x))

def smoothstep(edge0, edge1, x):
    t = clamp((x - edge0) / (edge1 - edge0), 0.0, 1.0)
    return t * t * (3.0 - 2.0 * t)

# --- v0.5.0 Level-Up: Complex, Number Theory, ML Activations & Advanced Stats ---
def complex_add(a, b):
    return (complex(a[0], a[1]) if isinstance(a, (tuple, list)) else complex(a)) + (complex(b[0], b[1]) if isinstance(b, (tuple, list)) else complex(b))

def complex_mul(a, b):
    return (complex(a[0], a[1]) if isinstance(a, (tuple, list)) else complex(a)) * (complex(b[0], b[1]) if isinstance(b, (tuple, list)) else complex(b))

def complex_abs(a):
    c = complex(a[0], a[1]) if isinstance(a, (tuple, list)) else complex(a)
    return abs(c)

def complex_phase(a):
    c = complex(a[0], a[1]) if isinstance(a, (tuple, list)) else complex(a)
    return math.atan2(c.imag, c.real)

def totient(n):
    n = int(n)
    if n <= 0:
        return 0
    res = n
    p = 2
    temp = n
    while p * p <= temp:
        if temp % p == 0:
            while temp % p == 0:
                temp //= p
            res -= res // p
        p += 1
    if temp > 1:
        res -= res // temp
    return res

def is_perfect(n):
    n = int(n)
    if n < 2:
        return False
    s = 1
    i = 2
    while i * i <= n:
        if n % i == 0:
            s += i
            if i * i != n:
                s += n // i
        i += 1
    return s == n

def geometric_mean(arr):
    vals = [float(x) for x in arr]
    if not vals:
        return 0.0
    return math.exp(sum(math.log(v) for v in vals) / len(vals))

def harmonic_mean(arr):
    vals = [float(x) for x in arr]
    if not vals:
        return 0.0
    return len(vals) / sum(1.0 / v for v in vals)

def mode(arr):
    counts = {}
    for x in arr:
        counts[x] = counts.get(x, 0) + 1
    return max(counts, key=counts.get) if counts else None

def skewness(arr):
    vals = [float(x) for x in arr]
    n = len(vals)
    if n < 3:
        return 0.0
    m = sum(vals) / n
    s = stdev(vals)
    if s == 0:
        return 0.0
    return sum(((x - m) / s) ** 3 for x in vals) / n

def kurtosis(arr):
    vals = [float(x) for x in arr]
    n = len(vals)
    if n < 4:
        return 0.0
    m = sum(vals) / n
    s = stdev(vals)
    if s == 0:
        return 0.0
    return sum(((x - m) / s) ** 4 for x in vals) / n - 3.0

def clamp01(x):
    return clamp(x, 0.0, 1.0)

def inverse_lerp(a, b, v):
    return 0.0 if a == b else (v - a) / (b - a)

def remap(in_min, in_max, out_min, out_max, v):
    return lerp(out_min, out_max, inverse_lerp(in_min, in_max, v))

def gelu(x):
    x = float(x)
    return 0.5 * x * (1.0 + math.tanh(math.sqrt(2.0 / math.pi) * (x + 0.044715 * (x ** 3))))

def swish(x, beta=1.0):
    x = float(x)
    return x * sigmoid(beta * x)

def mish(x):
    x = float(x)
    return x * math.tanh(math.log1p(math.exp(min(x, 40.0))))

def log_softmax(arr):
    vals = [float(x) for x in arr]
    m = max(vals)
    lse = m + math.log(sum(math.exp(v - m) for v in vals))
    return [v - lse for v in vals]

def cross_entropy(y_true, y_pred, eps=1e-12):
    return -sum(float(t) * math.log(max(eps, min(1.0 - eps, float(p)))) for t, p in zip(y_true, y_pred))

def cosine_sim(a, b):
    na = norm(a)
    nb = norm(b)
    if na == 0 or nb == 0:
        return 0.0
    return sum(float(x) * float(y) for x, y in zip(a, b)) / (na * nb)

EXPORT = XModule(
    "mathX",
    pi=pi, e=e, tau=tau, phi=phi, inf=inf, nan=nan,
    abs=abs_val, sqrt=sqrt, cbrt=cbrt, pow=pow_val, exp=exp, exp2=exp2, expm1=expm1,
    log=log, log2=log2, log10=log10, log1p=log1p, floor=floor, ceil=ceil, round=round_val,
    trunc=trunc, sgn=sgn, sign=sign, frac=frac, smoothstep=smoothstep,
    clamp=clamp, clamp01=clamp01, lerp=lerp, inverse_lerp=inverse_lerp, remap=remap,
    factorial=factorial, gcd=gcd, lcm=lcm,
    comb=comb, perm=perm, nCr=comb, nPr=perm,
    is_prime=is_prime, primes_up_to=primes_up_to, sieve=primes_up_to,
    prime_factors=prime_factors, next_prime=next_prime, is_power_of_two=is_power_of_two,
    mod_pow=mod_pow, mod_inv=mod_inv, fib=fib, totient=totient, is_perfect=is_perfect,
    sin=sin, cos=cos, tan=tan, asin=asin, acos=acos, atan=atan, atan2=atan2,
    sinh=sinh, cosh=cosh, tanh=tanh, asinh=asinh, acosh=acosh, atanh=atanh,
    deg2rad=deg2rad, rad2deg=rad2deg, degrees=rad2deg, radians=deg2rad, hypot=hypot,
    complex_add=complex_add, complex_mul=complex_mul, complex_abs=complex_abs, complex_phase=complex_phase,
    mean=mean, median=median, mode=mode, geometric_mean=geometric_mean, harmonic_mean=harmonic_mean,
    variance=variance, stdev=stdev, std=stdev, skewness=skewness, kurtosis=kurtosis,
    erf=erf, erfc=erfc, gamma=gamma, lgamma=lgamma,
    sigmoid=sigmoid, relu=relu, leaky_relu=leaky_relu, softmax=softmax,
    gelu=gelu, swish=swish, mish=mish, log_softmax=log_softmax, cross_entropy=cross_entropy,
    percentile=percentile, iqr=iqr, covariance=covariance, correlation=correlation, zscore=zscore,
    dist_euclidean=dist_euclidean, dist_manhattan=dist_manhattan, norm=norm, cosine_sim=cosine_sim
)

