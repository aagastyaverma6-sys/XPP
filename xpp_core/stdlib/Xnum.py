"""
Xnum - Numerical Array & Matrix Computing for X++ (Numpy counterpart)
Supports multidimensional arrays, shapes, reshaping, mathematical ops,
broadcasting, linear algebra dot products, and reductions.
"""

import math
import random as _py_random
from . import XModule

try:
    import numpy as _numpy
except Exception:
    _numpy = None

class NDArray:
    """Multidimensional Array implementation in pure X++ Python runtime."""
    def __init__(self, data, shape=None):
        if isinstance(data, NDArray):
            self.data = list(data.data)
            self.shape = list(data.shape)
        elif isinstance(data, list):
            flat, s = self._flatten(data)
            self.data = flat
            self.shape = shape or s
        else:
            self.data = [data]
            self.shape = shape or [1]

    def _flatten(self, lst):
        if not isinstance(lst, list):
            return [lst], []
        if not lst:
            return [], [0]
        if not isinstance(lst[0], list):
            return list(lst), [len(lst)]
        flat = []
        sub_shapes = []
        for item in lst:
            f, s = self._flatten(item)
            flat.extend(f)
            sub_shapes.append(s)
        return flat, [len(lst)] + sub_shapes[0]

    @property
    def size(self):
        p = 1
        for dim in self.shape: p *= dim
        return p

    @property
    def ndim(self):
        return len(self.shape)

    def to_list(self):
        def _unflatten(data, shape):
            if not shape:
                return data[0] if data else 0
            if len(shape) == 1:
                return data[:shape[0]]
            step = 1
            for d in shape[1:]: step *= d
            res = []
            for i in range(shape[0]):
                chunk = data[i * step : (i + 1) * step]
                res.append(_unflatten(chunk, shape[1:]))
            return res
        return _unflatten(self.data, self.shape)

    def reshape(self, new_shape):
        p = 1
        for d in new_shape: p *= d
        if p != self.size:
            raise ValueError(f"Cannot reshape array of size {self.size} into shape {new_shape}")
        return NDArray(list(self.data), list(new_shape))

    def transpose(self):
        if len(self.shape) != 2:
            return NDArray(list(self.data), list(reversed(self.shape)))
        rows, cols = self.shape
        trans_data = [0] * (rows * cols)
        for r in range(rows):
            for c in range(cols):
                trans_data[c * rows + r] = self.data[r * cols + c]
        return NDArray(trans_data, [cols, rows])

    def flatten(self):
        return NDArray(list(self.data), [self.size])

    def __getitem__(self, item):
        lst = self.to_list()
        return lst[item]

    def __repr__(self):
        return f"array({self.to_list()})"


# Array Creation
def array(data):
    return NDArray(data)

def _norm_shape(shape_args):
    if len(shape_args) == 1:
        s = shape_args[0]
        return [s] if isinstance(s, int) else list(s)
    return list(shape_args)

def zeros(*shape):
    s = _norm_shape(shape)
    size = 1
    for d in s: size *= d
    return NDArray([0] * size, s)

def ones(*shape):
    s = _norm_shape(shape)
    size = 1
    for d in s: size *= d
    return NDArray([1] * size, s)

def full(shape, fill_value):
    if isinstance(shape, int): shape = [shape]
    size = 1
    for s in shape: size *= s
    return NDArray([fill_value] * size, shape)

def eye(n):
    res = zeros([n, n])
    for i in range(n):
        res.data[i * n + i] = 1
    return res

def identity(n):
    return eye(n)

def arange(start, stop=None, step=1):
    if stop is None:
        start, stop = 0, start
    data = []
    curr = start
    if step > 0:
        while curr < stop:
            data.append(curr)
            curr += step
    elif step < 0:
        while curr > stop:
            data.append(curr)
            curr += step
    return NDArray(data, [len(data)])

def linspace(start, stop, num=50):
    if num <= 1:
        return NDArray([start], [1])
    step = (stop - start) / (num - 1)
    data = [start + i * step for i in range(num)]
    return NDArray(data, [num])

def random(shape):
    if isinstance(shape, int): shape = [shape]
    size = 1
    for s in shape: size *= s
    data = [_py_random.random() for _ in range(size)]
    return NDArray(data, shape)


# Operations
def reshape(arr, shape):
    if isinstance(arr, NDArray):
        return arr.reshape(shape)
    return NDArray(arr).reshape(shape)

def transpose(arr):
    if isinstance(arr, NDArray):
        return arr.transpose()
    return NDArray(arr).transpose()

def flatten(arr):
    if isinstance(arr, NDArray):
        return arr.flatten()
    return NDArray(arr).flatten()

def _np():
    try:
        import numpy as np
        return np
    except Exception:
        return None


def dot(a, b):
    np = _np()
    if np is not None:
        va = a.to_list() if isinstance(a, NDArray) else a
        vb = b.to_list() if isinstance(b, NDArray) else b
        res = np.dot(va, vb)
        if np.ndim(res) == 0:
            return float(res) if isinstance(res, (np.floating, float)) else int(res)
        return NDArray(res.tolist())
    a = a if isinstance(a, NDArray) else NDArray(a)
    b = b if isinstance(b, NDArray) else NDArray(b)
    if len(a.shape) == 1 and len(b.shape) == 1:
        if a.shape[0] != b.shape[0]:
            raise ValueError("Shapes not aligned for 1D dot product")
        return sum(x * y for x, y in zip(a.data, b.data))
    if len(a.shape) == 2 and len(b.shape) == 2:
        r1, c1 = a.shape
        r2, c2 = b.shape
        if c1 != r2:
            raise ValueError(f"Cannot multiply matrix ({r1}x{c1}) and ({r2}x{c2})")
        res_data = [0] * (r1 * c2)
        for i in range(r1):
            for k in range(c1):
                aik = a.data[i * c1 + k]
                for j in range(c2):
                    res_data[i * c2 + j] += aik * b.data[k * c2 + j]
        return NDArray(res_data, [r1, c2])
    return [x * y for x, y in zip(a.data, b.data)]

def matmul(a, b):
    return dot(a, b)

def sum_vals(arr, axis=None):
    arr = arr if isinstance(arr, NDArray) else NDArray(arr)
    if axis is None:
        return sum(arr.data)
    # 2D axis reduction
    if len(arr.shape) == 2:
        r, c = arr.shape
        if axis == 0:
            return [sum(arr.data[i * c + j] for i in range(r)) for j in range(c)]
        elif axis == 1:
            return [sum(arr.data[i * c + j] for j in range(c)) for i in range(r)]
    return sum(arr.data)

def mean_vals(arr, axis=None):
    np = _np()
    if np is not None and axis is None:
        v = arr.to_list() if isinstance(arr, NDArray) else arr
        return float(np.mean(v))
    arr = arr if isinstance(arr, NDArray) else NDArray(arr)
    s = sum_vals(arr, axis)
    if axis is None:
        return s / arr.size
    count = arr.shape[axis]
    if isinstance(s, list):
        return [v / count for v in s]
    return s / count

def std_vals(arr, axis=None):
    np = _np()
    if np is not None and axis is None:
        v = arr.to_list() if isinstance(arr, NDArray) else arr
        return float(np.std(v))
    arr = arr if isinstance(arr, NDArray) else NDArray(arr)
    m = mean_vals(arr, axis)
    if axis is None:
        return math.sqrt(sum((x - m) ** 2 for x in arr.data) / arr.size)
    return [0.0]

def min_val(arr):
    arr = arr if isinstance(arr, NDArray) else NDArray(arr)
    return min(arr.data)

def max_val(arr):
    arr = arr if isinstance(arr, NDArray) else NDArray(arr)
    return max(arr.data)

def norm(v):
    arr = v.data if isinstance(v, NDArray) else v
    return math.sqrt(sum(float(x) ** 2 for x in arr))

def cross(u, v):
    u = u.data if isinstance(u, NDArray) else u
    v = v.data if isinstance(v, NDArray) else v
    return [
        u[1] * v[2] - u[2] * v[1],
        u[2] * v[0] - u[0] * v[2],
        u[0] * v[1] - u[1] * v[0]
    ]

def clip(arr, a_min, a_max):
    arr = arr if isinstance(arr, NDArray) else NDArray(arr)
    return NDArray([max(a_min, min(a_max, x)) for x in arr.data], list(arr.shape))

def cumsum(arr):
    arr = arr if isinstance(arr, NDArray) else NDArray(arr)
    res = []
    total = 0.0
    for x in arr.data:
        total += float(x)
        res.append(total)
    return NDArray(res, list(arr.shape))

def diff(arr, n=1):
    arr = arr if isinstance(arr, NDArray) else NDArray(arr)
    d = list(arr.data)
    for _ in range(n):
        d = [d[i+1] - d[i] for i in range(len(d) - 1)]
    return NDArray(d, [len(d)])

def argmax(arr):
    arr = arr if isinstance(arr, NDArray) else NDArray(arr)
    if not arr.data: return -1
    return max(range(len(arr.data)), key=lambda i: arr.data[i])

def argmin(arr):
    arr = arr if isinstance(arr, NDArray) else NDArray(arr)
    if not arr.data: return -1
    return min(range(len(arr.data)), key=lambda i: arr.data[i])

def sort(arr):
    arr = arr if isinstance(arr, NDArray) else NDArray(arr)
    return NDArray(sorted(arr.data), list(arr.shape))

def argsort(arr):
    arr = arr if isinstance(arr, NDArray) else NDArray(arr)
    return sorted(range(len(arr.data)), key=lambda i: arr.data[i])

def unique(arr):
    arr = arr if isinstance(arr, NDArray) else NDArray(arr)
    seen = set()
    out = []
    for x in arr.data:
        if x not in seen:
            seen.add(x)
            out.append(x)
    return NDArray(out, [len(out)])

def diag(v):
    if isinstance(v, NDArray) and len(v.shape) == 2:
        m, n = v.shape
        k = min(m, n)
        return NDArray([v.data[i * n + i] for i in range(k)], [k])
    vals = v.data if isinstance(v, NDArray) else list(v)
    n = len(vals)
    res = [0.0] * (n * n)
    for i in range(n):
        res[i * n + i] = float(vals[i])
    return NDArray(res, [n, n])

def outer(u, v):
    u = u.data if isinstance(u, NDArray) else list(u)
    v = v.data if isinstance(v, NDArray) else list(v)
    res = []
    for a in u:
        for b in v:
            res.append(float(a) * float(b))
    return NDArray(res, [len(u), len(v)])

def concatenate(arrays, axis=0):
    flat = []
    for a in arrays:
        arr = a if isinstance(a, NDArray) else NDArray(a)
        flat.extend(arr.data)
    return NDArray(flat, [len(flat)])

def stack(arrays, axis=0):
    return concatenate(arrays, axis)

def logspace(start, stop, num=50, base=10.0):
    if num <= 0: return NDArray([], [0])
    if num == 1: return NDArray([base ** start], [1])
    step = (stop - start) / (num - 1)
    vals = [base ** (start + i * step) for i in range(num)]
    return NDArray(vals, [num])

def repeat(arr, repeats):
    arr = arr if isinstance(arr, NDArray) else NDArray(arr)
    res = []
    for x in arr.data:
        res.extend([x] * int(repeats))
    return NDArray(res, [len(res)])

def where(cond, x, y):
    c = cond.data if isinstance(cond, NDArray) else list(cond)
    x_val = x.data if isinstance(x, NDArray) else ([x] * len(c) if isinstance(x, (int, float)) else list(x))
    y_val = y.data if isinstance(y, NDArray) else ([y] * len(c) if isinstance(y, (int, float)) else list(y))
    res = [x_val[i] if c[i] else y_val[i] for i in range(len(c))]
    return NDArray(res, [len(res)])

def nonzero(arr):
    arr = arr if isinstance(arr, NDArray) else NDArray(arr)
    return [i for i, v in enumerate(arr.data) if v != 0]

def all_close(a, b, rtol=1e-5, atol=1e-8):
    a = a.data if isinstance(a, NDArray) else list(a)
    b = b.data if isinstance(b, NDArray) else list(b)
    if len(a) != len(b): return False
    for x, y in zip(a, b):
        if abs(float(x) - float(y)) > (atol + rtol * abs(float(y))):
            return False
    return True

# --- v0.5.0 Level-Up: Shape, Stacking, Triangular, Stats & Histogram ---
def zeros_like(arr):
    a = arr if isinstance(arr, NDArray) else NDArray(arr)
    return zeros(a.shape)

def ones_like(arr):
    a = arr if isinstance(arr, NDArray) else NDArray(arr)
    return ones(a.shape)

def vstack(arrays):
    rows = []
    for a in arrays:
        nd = a if isinstance(a, NDArray) else NDArray(a)
        if nd.ndim == 1:
            rows.append(nd.to_list())
        else:
            rows.extend(nd.to_list())
    return NDArray(rows)

def hstack(arrays):
    nds = [a if isinstance(a, NDArray) else NDArray(a) for a in arrays]
    if all(n.ndim == 1 for n in nds):
        out = []
        for n in nds:
            out.extend(n.data)
        return NDArray(out)
    rows = [n.to_list() for n in nds]
    merged = []
    for r_idx in range(len(rows[0])):
        row = []
        for mat in rows:
            row.extend(mat[r_idx])
        merged.append(row)
    return NDArray(merged)

def tile(arr, reps):
    a = arr if isinstance(arr, NDArray) else NDArray(arr)
    return NDArray(a.data * int(reps))

def pad(arr, pad_width, constant_value=0.0):
    a = arr if isinstance(arr, NDArray) else NDArray(arr)
    if isinstance(pad_width, int):
        left = right = pad_width
    else:
        left, right = int(pad_width[0]), int(pad_width[1])
    return NDArray([constant_value] * left + list(a.data) + [constant_value] * right)

def roll(arr, shift):
    a = arr if isinstance(arr, NDArray) else NDArray(arr)
    if not a.data:
        return NDArray([])
    s = int(shift) % len(a.data)
    return NDArray(a.data[-s:] + a.data[:-s]) if s else NDArray(list(a.data))

def flip(arr):
    a = arr if isinstance(arr, NDArray) else NDArray(arr)
    return NDArray(list(reversed(a.to_list())))

def triu(arr, k=0):
    a = arr if isinstance(arr, NDArray) else NDArray(arr)
    mat = a.to_list()
    return NDArray([[mat[i][j] if j - i >= k else 0.0 for j in range(len(mat[0]))] for i in range(len(mat))])

def tril(arr, k=0):
    a = arr if isinstance(arr, NDArray) else NDArray(arr)
    mat = a.to_list()
    return NDArray([[mat[i][j] if j - i <= k else 0.0 for j in range(len(mat[0]))] for i in range(len(mat))])

def trace(arr):
    a = arr if isinstance(arr, NDArray) else NDArray(arr)
    mat = a.to_list()
    return sum(mat[i][i] for i in range(min(len(mat), len(mat[0]))))

def median(arr):
    a = arr if isinstance(arr, NDArray) else NDArray(arr)
    s = sorted(a.data)
    n = len(s)
    if n == 0: return 0.0
    mid = n // 2
    return (s[mid - 1] + s[mid]) / 2.0 if n % 2 == 0 else s[mid]

def percentile(arr, q):
    a = arr if isinstance(arr, NDArray) else NDArray(arr)
    s = sorted(a.data)
    if not s: return 0.0
    pos = (len(s) - 1) * (float(q) / 100.0)
    lo = int(math.floor(pos))
    hi = min(lo + 1, len(s) - 1)
    return s[lo] + (s[hi] - s[lo]) * (pos - lo)

def histogram(arr, bins=10):
    a = arr if isinstance(arr, NDArray) else NDArray(arr)
    if not a.data:
        return [], []
    lo, hi = min(a.data), max(a.data)
    if lo == hi:
        return [len(a.data)], [lo, hi]
    step = (hi - lo) / bins
    edges = [lo + i * step for i in range(bins + 1)]
    counts = [0] * bins
    for v in a.data:
        idx = min(bins - 1, int((v - lo) / step))
        counts[idx] += 1
    return counts, edges

EXPORT = XModule(
    "Xnum",
    NDArray=NDArray,
    array=array, zeros=zeros, ones=ones, full=full, eye=eye, identity=identity,
    zeros_like=zeros_like, ones_like=ones_like,
    arange=arange, linspace=linspace, random=random,
    reshape=reshape, transpose=transpose, flatten=flatten,
    vstack=vstack, hstack=hstack, tile=tile, pad=pad, roll=roll, flip=flip,
    triu=triu, tril=tril, trace=trace,
    dot=dot, matmul=matmul, norm=norm, cross=cross,
    sum=sum_vals, mean=mean_vals, std=std_vals, median=median, percentile=percentile, histogram=histogram,
    min=min_val, max=max_val, clip=clip,
    cumsum=cumsum, diff=diff, argmax=argmax, argmin=argmin,
    sort=sort, argsort=argsort, unique=unique, diag=diag, outer=outer,
    concatenate=concatenate, stack=stack, logspace=logspace, repeat=repeat,
    where=where, nonzero=nonzero, all_close=all_close
)

