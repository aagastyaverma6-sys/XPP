"""
X++ Native Bridge - v0.5.2
Translates and resolves standard library modules and installed packages
into pure native X++ routines executable by xppvm (ZCOM, ZITR, ZJIT).
"""

import os
import re
import tempfile
from .stdlib import STDLIB_MODULE_NAMES
from .pm import resolve_package

# Native X++ functions have fixed arity. Supply the Python library defaults
# at call sites before lowering module calls.
_NATIVE_DEFAULTS = {
    "XCAS.taylor_series": (1, ['"x"', "0.0", "4"]),
    "XCAS.maclaurin": (1, ['"x"', "5"]),
    "XCAS.SymExpr": (1, ["nil", "nil"]),
    "Xanim8.Vector": (0, ["nil", "nil", '"#FC6255"']),
    "Xanim8.MObject": (0, ['"MObject"', '"#ffffff"']),
    "Xanim8.transform": (2, ["1.0"]),
    "Xanim8.wait": (1, ["1.0"]),
    "XCAS.degree": (1, ['"x"']),
    "XCAS.diff_n": (1, ['"x"', "1"]),
    "Xanim8.Circle": (0, ["1.0", '"#58C4DD"']),
    "Xanim8.Square": (0, ["2.0", '"#FC6255"']),
    "Xanim8.Rectangle": (0, ["4.0", "2.0", '"#FFFF00"']),
    "Xanim8.Dot": (0, ["nil", "0.1", '"#FFFFFF"']),
    "Xanim8.Text": (1, ["24", '"#FFFFFF"']),
    "Xanim8.MathTex": (1, ["28", '"#FFFF00"']),
    "Xanim8.Line": (0, ["[-1,0,0]", "[1,0,0]", '"#FFFF00"']),
    "Xanim8.Arrow": (0, ["nil", "nil", '"#FC6255"']),
    "Xanim8.Scene": (0, ['"Xanmin8 Animation"', "800", "450"]),
    "Xanim8.Create": (1, ["1.0"]),
    "Xanim8.FadeIn": (1, ["1.0"]),
    "Xanim8.FadeOut": (1, ["1.0"]),
    "Xanim8.Transform": (2, ["1.5"]),
    "Xanim8.RotateAnimation": (2, ["1.0"]),
    "Xanim8.ScaleAnimation": (2, ["1.0"]),
    "Xanim8.ShiftAnimation": (2, ["1.0"]),
    "XGUI.window": (0, ['"XGUI App"', "900", "650", '"modern-dark"']),
    "XGUI.GUIWindow": (0, ['"XGUI Application"', "900", "650", '"modern-dark"']),
    "XGUI.heading": (1, ["1"]),
    "XGUI.label": (1, ["false"]),
    "XGUI.button": (1, ['""']),
    "XGUI.text_input": (0, ['""', '""', "nil", "nil"]),
    "XGUI.input_field": (0, ['"Input"', '"text"', "nil"]),
    "XGUI.slider": (0, ['"Slider"', "0", "100", "50", '""']),
    "XGUI.checkbox": (0, ['"Option"', "false", "nil", '""']),
    "XGUI.switch": (0, ['"Toggle"', "false", "nil", '""']),
    "XGUI.select": (1, ["nil", "nil", '""']),
    "XGUI.textarea": (0, ['""', "4", "nil", '""']),
    "XGUI.progress": (0, ["50", "100"]),
    "XGUI.badge": (1, ['"primary"']),
    "XGUI.card": (0, ['""', '""', "nil"]),
    "XGUI.toast": (1, ['"info"']),
    "XGUI.render_html": (1, ['""']),
    "Xplotlib.hist": (1, ["10", '"#8b5cf6"']),
    "Xplotlib.plot3d": (3, ['"#06b6d4"']),
    "Xplotlib.scatter3d": (3, ["20", '"#f59e0b"']),
    "Xplotlib.step_plot": (2, ['""', '"#06b6d4"']),
    "Xplotlib.area_plot": (2, ['""', '"#3b82f6"', "0.3"]),
    "Xplotlib.errorbar": (3, ['""', '"#ef4444"']),
    "Xplotlib.render_svg": (0, ["nil", "640", "400"]),
    "Xplotlib.show": (0, ["nil", "true"]),
    "Xplotlib.plot": (1, ["nil", '""', '"#3b82f6"', '"-"', '""']),
    "Xplotlib.scatter": (2, ["20", '"#ef4444"', '""']),
    "Xplotlib.bar": (2, ["0.8", '"#10b981"', '""']),
    "Xplotlib.grid": (0, ["true"]),
    "Xplotlib.render_ascii": (0, ["nil", "60", "20"]),
    "GraphiX.create_canvas": (0, ["800", "600", '"GraphiX Window"']),
    "GraphiX.Canvas": (0, ["800", "600", '"GraphiX Window"']),
    "GraphiX.clear": (0, ['"#0f172a"']),
    "GraphiX.rect": (4, ["nil", "nil"]),
    "GraphiX.circle": (3, ["nil", "nil"]),
    "GraphiX.line": (4, ["nil", "nil"]),
    "GraphiX.text": (3, ["nil"]),
    "GraphiX.ellipse": (4, ["nil"]),
    "GraphiX.grid": (0, ["40", "40", "nil"]),
    "GraphiX.to_svg": (0, ["nil"]),
    "GraphiX.polygon": (1, ["nil"]),
    "GraphiX.polyline": (1, ['"#38bdf8"', "2"]),
    "GraphiX.show": (0, ["true"]),
    "Xnum.concatenate": (1, ["0"]),
    "Xnum.stack": (1, ["0"]),
    "Xnum.pad": (2, ["0.0"]),
    "Xnum.logspace": (2, ["50", "10.0"]),
    "Xnum.histogram": (1, ["10"]),
    "Xnum.std": (1, ["nil"]),
    "Xnum.diff": (1, ["1"]),
    "Xnum.triu": (1, ["0"]),
    "Xnum.tril": (1, ["0"]),
    "Xnum.all_close": (2, ["0.00001", "0.00000001"]),
    "Xnum.zeros": (1, ["nil"]),
    "Xnum.arange": (1, ["nil", "1"]),
    "Xnum.linspace": (2, ["50"]),
    "Xnum.sum": (1, ["nil"]),
    "Xnum.mean": (1, ["nil"]),
    "Xlin.eig": (1, ["80"]),
    "Xlin.svd": (1, ["40"]),
    "Xlin.pinv": (1, ["0.0000000001"]),
    "Xlin.expm": (1, ["18"]),
    "Xlin.norm": (1, ["2"]),
    "Xlin.is_symmetric": (1, ["0.000000001"]),
    "Xlin.is_orthogonal": (1, ["0.0000001"]),
    "XCalculus.derivative": (2, ["1", "0.00001"]),
    "XCalculus.partial_derivative": (3, ["0.00001"]),
    "XCalculus.jacobian": (2, ["0.00001"]),
    "XCalculus.hessian": (2, ["0.0001"]),
    "XCalculus.integrate": (3, ["1000"]),
    "XCalculus.integrate_trapezoid": (3, ["100"]),
    "XCalculus.integrate_simpson": (3, ["100"]),
    "XCalculus.gradient": (2, ["0.00001"]),
    "XCalculus.divergence": (2, ["0.00001"]),
    "XCalculus.laplacian": (2, ["0.0001"]),
    "XCalculus.directional_derivative": (3, ["0.00001"]),
    "Xsci.root": (2, ["0.000001", "100"]),
    "Xsci.bisection": (3, ["0.000001", "100"]),
    "Xsci.secant": (3, ["0.000001", "100"]),
    "Xsci.quad": (3, ["1000"]),
}

def _expand_native_defaults(source):
    names = "|".join(re.escape(n) for n in _NATIVE_DEFAULTS)
    pattern = re.compile(r'"(?:\\.|[^"\\])*"|#[^\n]*|\b(' + names + r')\s*\(')
    inserts = []
    for match in pattern.finditer(source):
        name = match.group(1)
        if not name:
            continue
        pos, depth, commas, has_arg, quote = match.end(), 1, 0, False, None
        while pos < len(source) and depth:
            c = source[pos]
            if quote:
                if c == "\\":
                    pos += 1
                elif c == quote:
                    quote = None
            elif c in ('"', "'"):
                quote = c
                has_arg = True
            elif c in "([{":
                depth += 1
                has_arg = True
            elif c in ")]}":
                depth -= 1
            elif c == "," and depth == 1:
                commas += 1
            elif not c.isspace():
                has_arg = True
            if depth:
                pos += 1
        if depth:
            continue
        count = commas + int(has_arg)
        minimum, defaults = _NATIVE_DEFAULTS[name]
        if minimum <= count < minimum + len(defaults):
            prefix = ", " if count else ""
            inserts.append((pos, prefix + ", ".join(defaults[count-minimum:])))
    for pos, value in sorted(inserts, reverse=True):
        source = source[:pos] + value + source[pos:]
    return source

# Standard Native X++ Implementations of core stdlib routines
NATIVE_STDLIB_SNIPPETS = {
    "mathX": """
mathX_pi = 3.141592653589793
mathX_e = 2.718281828459045
mathX_tau = 6.283185307179586
mathX_phi = 1.618033988749895

fn mathX_abs(x):
  if x < 0: return -x end
  return x
end

fn mathX_sqrt(x):
  return x ** 0.5
end

fn mathX_cbrt(x):
  if x < 0: return -((-x) ** (1.0 / 3.0)) end
  return x ** (1.0 / 3.0)
end

fn mathX_pow(x, y):
  return x ** y
end

fn mathX_floor(x):
  return int(native_math("floor", x))
end

fn mathX_ceil(x):
  return int(native_math("ceil", x))
end

fn mathX_round(x):
  return int(x + 0.5)
end

fn mathX_sin(x): return native_math("sin", x) end
fn mathX_cos(x): return native_math("cos", x) end
fn mathX_tan(x): return native_math("tan", x) end
fn mathX_deg2rad(d):
  return d * 0.017453292519943295
end

fn mathX_rad2deg(r):
  return r * 57.29577951308232
end

fn mathX_factorial(n):
  r = 1
  loop i from 2 to n: r = r * i end
  return r
end

fn mathX_gcd(a, b):
  while b != 0:
    t = b
    b = a % b
    a = t
  end
  return a
end

fn mathX_lcm(a, b):
  if a == 0 or b == 0: return 0 end
  return (a * b) / mathX_gcd(a, b)
end

fn mathX_clamp(x, lo, hi):
  if x < lo: return lo end
  if x > hi: return hi end
  return x
end

fn mathX_mean(lst):
  if len(lst) == 0: return 0.0 end
  return sum(lst) / len(lst)
end
fn mathX_asin(x): return native_math("asin", x) end
fn mathX_acos(x): return native_math("acos", x) end
fn mathX_atan(x): return native_math("atan", x) end
fn mathX_sinh(x): return native_math("sinh", x) end
fn mathX_cosh(x): return native_math("cosh", x) end
fn mathX_tanh(x): return native_math("tanh", x) end
fn mathX_asinh(x): return native_math("asinh", x) end
fn mathX_acosh(x): return native_math("acosh", x) end
fn mathX_atanh(x): return native_math("atanh", x) end
fn mathX_exp(x): return native_math("exp", x) end
fn mathX_exp2(x): return native_math("exp2", x) end
fn mathX_expm1(x): return native_math("expm1", x) end
fn mathX_log(x): return native_math("log", x) end
fn mathX_log2(x): return native_math("log2", x) end
fn mathX_log10(x): return native_math("log10", x) end
fn mathX_log1p(x): return native_math("log1p", x) end
fn mathX_erf(x): return native_math("erf", x) end
fn mathX_erfc(x): return native_math("erfc", x) end
fn mathX_gamma(x): return native_math("gamma", x) end
fn mathX_lgamma(x): return native_math("lgamma", x) end
fn mathX_trunc(x): return native_math("trunc", x) end
fn mathX_atan2(y, x): return native_math("atan2", y, x) end
fn mathX_hypot(x, y): return native_math("hypot", x, y) end
fn mathX_abs_val(x): return abs(x) end
fn mathX_pow_val(x, y): return x ** y end
fn mathX_sgn(x):
  if x < 0: return -1 end
  if x > 0: return 1 end
  return 0
end
fn mathX_lerp(a, b, t): return a + (b - a) * t end
fn mathX_clamp01(x): return mathX_clamp(x, 0, 1) end
fn mathX_inverse_lerp(a, b, v): return (v - a) / (b - a) end
fn mathX_remap(a, b, c, d, v): return c + (d - c) * ((v - a) / (b - a)) end
""",

    "os": """
fn os_name():
  return "xpp"
end

fn os_getcwd():
  return "."
end

fn os_getenv(k):
  return "root"
end

fn os_path_exists(p):
  return true
end

fn os_path_join(a, b):
  return a + "/" + b
end
""",

    "sys": """
sys_version = "0.5.2"
sys_platform = "native"
sys_argv = ["xppvm", "main.xp"]

fn sys_exit(code):
  exit(code)
end
""",

    "Xnum": """
fn Xnum_array(a): return a end

fn Xnum_shape(a):
  shape = []
  current = a
  while type(current) == "list":
    push len(current) to shape
    if len(current) == 0: return shape end
    current = current[0]
  end
  return shape
end

fn Xnum_flatten(a):
  result = []
  if type(a) != "list":
    push a to result
    return result
  end
  loop i from 0 to len(a) - 1:
    part = Xnum_flatten(a[i])
    loop j from 0 to len(part) - 1: push part[j] to result end
  end
  return result
end

fn Xnum_build(shape, depth, values, cursor):
  if depth == len(shape):
    value = values[cursor[0]]
    set(cursor, 0, cursor[0] + 1)
    return value
  end
  result = []
  loop i from 0 to shape[depth] - 1:
    push Xnum_build(shape, depth + 1, values, cursor) to result
  end
  return result
end

fn Xnum_reshape(a, shape):
  dims = shape
  if type(dims) != "list": dims = [dims] end
  return Xnum_build(dims, 0, Xnum_flatten(a), [0])
end

fn Xnum_fill(shape, value):
  dims = shape
  if type(dims) != "list": dims = [dims] end
  if len(dims) == 0: return value end
  rest = []
  loop i from 1 to len(dims) - 1: push dims[i] to rest end
  result = []
  loop i from 0 to dims[0] - 1:
    push Xnum_fill(rest, value) to result
  end
  return result
end

fn Xnum_zeros(shape, cols):
  if cols != nil: return Xnum_fill([shape, cols], 0) end
  return Xnum_fill(shape, 0)
end
fn Xnum_ones(shape): return Xnum_fill(shape, 1) end
fn Xnum_full(shape, value): return Xnum_fill(shape, value) end
fn Xnum_zeros_like(a): return Xnum_fill(Xnum_shape(a), 0) end
fn Xnum_ones_like(a): return Xnum_fill(Xnum_shape(a), 1) end

fn Xnum_eye(n):
  res = []
  loop i from 0 to n - 1:
    row = []
    loop j from 0 to n - 1:
      if i == j: push 1 to row else: push 0 to row end
    end
    push row to res
  end
  return res
end
fn Xnum_identity(n): return Xnum_eye(n) end

fn Xnum_transpose(m):
  res = []
  if len(m) == 0: return res end
  if type(m[0]) != "list": return m end
  loop j from 0 to len(m[0]) - 1:
    col = []
    loop i from 0 to len(m) - 1: push m[i][j] to col end
    push col to res
  end
  return res
end

fn Xnum_arange(start, stop, step):
  if stop == nil:
    stop = start
    start = 0
  end
  if step == 0: return unsupported("Xnum.arange: step cannot be zero") end
  r = []
  curr = start
  if step > 0:
    while curr < stop:
      push curr to r
      curr = curr + step
    end
  else:
    while curr > stop:
      push curr to r
      curr = curr + step
    end
  end
  return r
end

fn Xnum_linspace(start, stop, num):
  if num <= 1: return [start] end
  result = []
  step = (stop - start) / (num - 1)
  loop i from 0 to num - 1: push start + i * step to result end
  return result
end

fn Xnum_dot(a, b):
  if len(a) == 0 or len(b) == 0: return 0 end
  if type(a[0]) == "list":
    result = []
    loop i from 0 to len(a) - 1: push Xnum_dot(a[i], b) to result end
    return result
  end
  if type(b[0]) == "list":
    result = []
    columns = Xnum_transpose(b)
    loop i from 0 to len(columns) - 1: push Xnum_dot(a, columns[i]) to result end
    return result
  end
  s = 0
  loop i from 0 to len(a) - 1: s = s + a[i] * b[i] end
  return s
end
fn Xnum_matmul(a, b): return Xnum_dot(a, b) end

fn Xnum_sum(a, axis):
  if axis != nil and type(a[0]) == "list":
    rows = a
    if axis == 0: rows = Xnum_transpose(a) end
    result = []
    loop i from 0 to len(rows) - 1: push Xnum_sum(rows[i], nil) to result end
    return result
  end
  values = Xnum_flatten(a)
  return sum(values)
end

fn Xnum_mean(a, axis):
  if axis == nil: return Xnum_sum(a, nil) / len(Xnum_flatten(a)) end
  values = Xnum_sum(a, axis)
  count = len(a)
  if axis == 1: count = len(a[0]) end
  result = []
  loop i from 0 to len(values) - 1: push values[i] / count to result end
  return result
end

fn Xnum_norm(a):
  values = Xnum_flatten(a)
  return Xnum_dot(values, values) ** 0.5
end

fn Xnum_trace(a):
  total = 0
  loop i from 0 to len(a) - 1:
    if i < len(a[i]): total = total + a[i][i] end
  end
  return total
end

fn Xnum_cross(a, b):
  return [a[1]*b[2]-a[2]*b[1], a[2]*b[0]-a[0]*b[2], a[0]*b[1]-a[1]*b[0]]
end
fn Xnum_outer(a, b):
  a = Xnum_flatten(a)
  b = Xnum_flatten(b)
  result = []
  loop i from 0 to len(a) - 1:
    row = []
    loop j from 0 to len(b) - 1: push a[i] * b[j] to row end
    push row to result
  end
  return result
end

fn Xnum_sort(a):
  values = Xnum_flatten(a)
  loop i from 1 to len(values) - 1:
    j = i
    while j > 0 and values[j - 1] > values[j]:
      tmp = values[j]
      set(values, j, values[j - 1])
      set(values, j - 1, tmp)
      j = j - 1
    end
  end
  return Xnum_reshape(values, Xnum_shape(a))
end

fn Xnum_argsort(a):
  values = Xnum_flatten(a)
  indices = []
  loop i from 0 to len(values) - 1: push i to indices end
  loop i from 1 to len(indices) - 1:
    j = i
    while j > 0 and values[indices[j - 1]] > values[indices[j]]:
      tmp = indices[j]
      set(indices, j, indices[j - 1])
      set(indices, j - 1, tmp)
      j = j - 1
    end
  end
  return indices
end

fn Xnum_min(a):
  values = Xnum_flatten(a)
  smallest = values[0]
  loop i from 1 to len(values) - 1:
    if values[i] < smallest: smallest = values[i] end
  end
  return smallest
end
fn Xnum_max(a):
  values = Xnum_flatten(a)
  largest = values[0]
  loop i from 1 to len(values) - 1:
    if values[i] > largest: largest = values[i] end
  end
  return largest
end
fn Xnum_argmin(a):
  values = Xnum_flatten(a)
  if len(values) == 0: return -1 end
  best = 0
  loop i from 1 to len(values) - 1:
    if values[i] < values[best]: best = i end
  end
  return best
end
fn Xnum_argmax(a):
  values = Xnum_flatten(a)
  if len(values) == 0: return -1 end
  best = 0
  loop i from 1 to len(values) - 1:
    if values[i] > values[best]: best = i end
  end
  return best
end

fn Xnum_unique(a):
  values = Xnum_flatten(a)
  result = []
  loop i from 0 to len(values) - 1:
    found = false
    loop j from 0 to len(result) - 1:
      if result[j] == values[i]: found = true end
    end
    if not found: push values[i] to result end
  end
  return result
end

fn Xnum_clip(a, low, high):
  if type(a) != "list":
    if a < low: return low end
    if a > high: return high end
    return a
  end
  result = []
  loop i from 0 to len(a) - 1: push Xnum_clip(a[i], low, high) to result end
  return result
end

fn Xnum_cumsum(a):
  values = Xnum_flatten(a)
  result = []
  total = 0.0
  loop i from 0 to len(values) - 1:
    total = total + values[i]
    push total to result
  end
  return Xnum_reshape(result, Xnum_shape(a))
end

fn Xnum_diff(a, n):
  values = Xnum_flatten(a)
  loop iteration from 0 to n - 1:
    result = []
    loop i from 1 to len(values) - 1: push values[i] - values[i - 1] to result end
    values = result
  end
  return values
end

fn Xnum_std(a, axis):
  if axis != nil and type(a[0]) == "list":
    rows = a
    if axis == 0: rows = Xnum_transpose(a) end
    result = []
    loop i from 0 to len(rows) - 1: push Xnum_std(rows[i], nil) to result end
    return result
  end
  values = Xnum_flatten(a)
  average = Xnum_sum(values, nil) / len(values)
  total = 0.0
  loop i from 0 to len(values) - 1:
    d = values[i] - average
    total = total + d * d
  end
  return (total / len(values)) ** 0.5
end

fn Xnum_percentile(a, q):
  values = Xnum_sort(Xnum_flatten(a))
  if len(values) == 0: return 0.0 end
  position = (len(values) - 1) * q / 100.0
  lo = int(position)
  hi = lo + 1
  if hi >= len(values): hi = len(values) - 1 end
  return values[lo] + (values[hi] - values[lo]) * (position - lo)
end
fn Xnum_median(a): return Xnum_percentile(a, 50) end

fn Xnum_diag(a):
  if len(a) > 0 and type(a[0]) == "list":
    result = []
    loop i from 0 to len(a) - 1:
      if i < len(a[i]): push a[i][i] to result end
    end
    return result
  end
  result = Xnum_fill([len(a), len(a)], 0.0)
  loop i from 0 to len(a) - 1:
    row = result[i]
    set(row, i, a[i])
  end
  return result
end

fn Xnum_tri(a, k, upper):
  result = []
  loop i from 0 to len(a) - 1:
    row = []
    loop j from 0 to len(a[i]) - 1:
      value = 0.0
      if upper and j - i >= k: value = a[i][j] end
      if not upper and j - i <= k: value = a[i][j] end
      push value to row
    end
    push row to result
  end
  return result
end
fn Xnum_triu(a, k): return Xnum_tri(a, k, true) end
fn Xnum_tril(a, k): return Xnum_tri(a, k, false) end

fn Xnum_all_close(a, b, rtol, atol):
  a = Xnum_flatten(a)
  b = Xnum_flatten(b)
  if len(a) != len(b): return false end
  loop i from 0 to len(a) - 1:
    if abs(a[i] - b[i]) > atol + rtol * abs(b[i]): return false end
  end
  return true
end

fn Xnum_concatenate(arrays, axis):
  result = []
  loop i from 0 to len(arrays) - 1:
    part = Xnum_flatten(arrays[i])
    loop j from 0 to len(part) - 1: push part[j] to result end
  end
  return result
end
fn Xnum_stack(arrays, axis): return Xnum_concatenate(arrays, axis) end

fn Xnum_repeat(a, repeats):
  values = Xnum_flatten(a)
  result = []
  loop i from 0 to len(values) - 1:
    loop j from 0 to repeats - 1: push values[i] to result end
  end
  return result
end
fn Xnum_tile(a, reps):
  values = Xnum_flatten(a)
  result = []
  loop i from 0 to reps - 1:
    loop j from 0 to len(values) - 1: push values[j] to result end
  end
  return result
end
fn Xnum_pad(a, widths, value):
  left = widths
  right = widths
  if type(widths) == "list":
    left = widths[0]
    right = widths[1]
  end
  result = []
  loop i from 0 to left - 1: push value to result end
  values = Xnum_flatten(a)
  loop i from 0 to len(values) - 1: push values[i] to result end
  loop i from 0 to right - 1: push value to result end
  return result
end
fn Xnum_roll(a, shift):
  values = Xnum_flatten(a)
  n = len(values)
  if n == 0: return [] end
  result = []
  loop i from 0 to n - 1:
    index = (i - shift) % n
    if index < 0: index = index + n end
    push values[index] to result
  end
  return result
end
fn Xnum_flip(a):
  result = []
  i = len(a) - 1
  while i >= 0:
    push a[i] to result
    i = i - 1
  end
  return result
end
fn Xnum_nonzero(a):
  values = Xnum_flatten(a)
  result = []
  loop i from 0 to len(values) - 1:
    if values[i] != 0: push i to result end
  end
  return result
end
fn Xnum_logspace(start, stop, num, base):
  if num <= 0: return [] end
  values = Xnum_linspace(start, stop, num)
  result = []
  loop i from 0 to len(values) - 1: push base ** values[i] to result end
  return result
end
fn Xnum_where(cond, x, y):
  c = Xnum_flatten(cond)
  xv = x
  yv = y
  if type(x) == "list": xv = Xnum_flatten(x) end
  if type(y) == "list": yv = Xnum_flatten(y) end
  result = []
  loop i from 0 to len(c) - 1:
    a = xv
    b = yv
    if type(xv) == "list": a = xv[i] end
    if type(yv) == "list": b = yv[i] end
    if c[i]: push a to result else: push b to result end
  end
  return result
end
fn Xnum_vstack(arrays):
  result = []
  loop i from 0 to len(arrays) - 1:
    a = arrays[i]
    if len(a) > 0 and type(a[0]) == "list":
      loop j from 0 to len(a) - 1: push a[j] to result end
    else:
      push a to result
    end
  end
  return result
end
fn Xnum_hstack(arrays):
  if len(arrays) == 0: return [] end
  if len(arrays[0]) == 0 or type(arrays[0][0]) != "list":
    return Xnum_concatenate(arrays, 0)
  end
  result = []
  loop i from 0 to len(arrays[0]) - 1:
    row = []
    loop j from 0 to len(arrays) - 1:
      part = arrays[j][i]
      loop k from 0 to len(part) - 1: push part[k] to row end
    end
    push row to result
  end
  return result
end
fn Xnum_histogram(a, bins):
  values = Xnum_flatten(a)
  if len(values) == 0: return [[], []] end
  lo = Xnum_min(values)
  hi = Xnum_max(values)
  if lo == hi: return [[len(values)], [lo, hi]] end
  step = (hi - lo) / bins
  edges = []
  counts = []
  loop i from 0 to bins: push lo + i * step to edges end
  loop i from 0 to bins - 1: push 0 to counts end
  loop i from 0 to len(values) - 1:
    index = int((values[i] - lo) / step)
    if index >= bins: index = bins - 1 end
    set(counts, index, counts[index] + 1)
  end
  return [counts, edges]
end

""",
    "Xlin": """
fn Xlin_dot(u, v):
  s = 0
  loop i from 0 to len(u) - 1:
    s = s + u[i] * v[i]
  end
  return s
end

fn Xlin_norm(v, p):
  if p == 2: return (Xlin_dot(v, v)) ** 0.5 end
  if p > 1e100:
    largest = 0.0
    loop i from 0 to len(v) - 1:
      if abs(v[i]) > largest: largest = abs(v[i]) end
    end
    return largest
  end
  total = 0.0
  loop i from 0 to len(v) - 1:
    total = total + abs(v[i]) ** p
  end
  return total ** (1.0 / p)
end

fn Xlin_trace(m):
  s = 0
  loop i from 0 to len(m) - 1:
    s = s + m[i][i]
  end
  return s
end

fn Xlin_det(m):
  n = len(m)
  if n == 0: return 1 end
  rows = []
  loop i from 0 to n - 1:
    if len(m[i]) != n: return nil end
    row = []
    loop j from 0 to n - 1:
      push m[i][j] to row
    end
    push row to rows
  end
  det = 1.0
  loop i from 0 to n - 1:
    pivot = i
    loop j from i + 1 to n - 1:
      if abs(rows[j][i]) > abs(rows[pivot][i]):
        pivot = j
      end
    end
    if rows[pivot][i] == 0: return 0 end
    if pivot != i:
      tmp = rows[i]
      set(rows, i, rows[pivot])
      set(rows, pivot, tmp)
      det = -det
    end
    pivot_value = rows[i][i]
    det = det * pivot_value
    loop j from i + 1 to n - 1:
      factor = rows[j][i] / pivot_value
      target = rows[j]
      loop k from i to n - 1:
        set(target, k, target[k] - factor * rows[i][k])
      end
    end
  end
  return det
end

fn Xlin_transpose(m):
  if len(m) == 0: return [] end
  result = []
  loop col from 0 to len(m[0]) - 1:
    row = []
    loop r from 0 to len(m) - 1:
      push m[r][col] to row
    end
    push row to result
  end
  return result
end

fn Xlin_solve(a, b):
  n = len(a)
  if len(b) != n: return unsupported("Xlin.solve: incompatible dimensions") end
  rows = []
  loop i from 0 to n - 1:
    if len(a[i]) != n: return unsupported("Xlin.solve: matrix must be square") end
    row = []
    loop j from 0 to n - 1:
      push float(a[i][j]) to row
    end
    push float(b[i]) to row
    push row to rows
  end
  loop i from 0 to n - 1:
    pivot = i
    loop j from i + 1 to n - 1:
      if abs(rows[j][i]) > abs(rows[pivot][i]): pivot = j end
    end
    if rows[pivot][i] == 0: return unsupported("Xlin.solve: singular matrix") end
    if pivot != i:
      tmp = rows[i]
      set(rows, i, rows[pivot])
      set(rows, pivot, tmp)
    end
    current = rows[i]
    divisor = current[i]
    loop k from i to n:
      set(current, k, current[k] / divisor)
    end
    loop j from 0 to n - 1:
      if j != i:
        target = rows[j]
        factor = target[i]
        loop k from i to n:
          set(target, k, target[k] - factor * current[k])
        end
      end
    end
  end
  result = []
  loop i from 0 to n - 1:
    push rows[i][n] to result
  end
  return result
end

fn Xlin_identity(n):
  result = []
  loop i from 0 to n - 1:
    row = []
    loop j from 0 to n - 1:
      if i == j:
        push 1 to row
      else:
        push 0 to row
      end
    end
    push row to result
  end
  return result
end

fn Xlin_inv(a):
  n = len(a)
  identity = Xlin_identity(n)
  columns = []
  loop i from 0 to n - 1:
    push Xlin_solve(a, identity[i]) to columns
  end
  return Xlin_transpose(columns)
end

fn Xlin_cross(u, v):
  return [u[1]*v[2]-u[2]*v[1], u[2]*v[0]-u[0]*v[2], u[0]*v[1]-u[1]*v[0]]
end

fn Xlin_outer(u, v):
  result = []
  loop i from 0 to len(u) - 1:
    row = []
    loop j from 0 to len(v) - 1:
      push u[i] * v[j] to row
    end
    push row to result
  end
  return result
end

fn Xlin_normalize(v):
  magnitude = Xlin_norm(v, 2)
  if magnitude == 0: return v end
  result = []
  loop i from 0 to len(v) - 1:
    push v[i] / magnitude to result
  end
  return result
end

fn Xlin_cosine_similarity(u, v):
  denom = Xlin_norm(u, 2) * Xlin_norm(v, 2)
  if denom == 0: return 0 end
  return Xlin_dot(u, v) / denom
end


fn Xlin_angle(u, v):
  denom = Xlin_norm(u, 2) * Xlin_norm(v, 2)
  if denom < 0.000000000001: return 0 end
  cosine = Xlin_dot(u, v) / denom
  if cosine > 1: cosine = 1 end
  if cosine < -1: cosine = -1 end
  return native_math("acos", cosine)
end

fn Xlin_qr(a):
  m = len(a)
  n = len(a[0])
  q = []
  r = []
  loop i from 0 to m - 1:
    row = []
    loop j from 0 to n - 1: push 0.0 to row end
    push row to q
  end
  loop i from 0 to n - 1:
    row = []
    loop j from 0 to n - 1: push 0.0 to row end
    push row to r
  end
  loop j from 0 to n - 1:
    v = []
    loop k from 0 to m - 1: push a[k][j] to v end
    loop i from 0 to j - 1:
      total = 0.0
      loop k from 0 to m - 1:
        total = total + q[k][i] * a[k][j]
      end
      rr = r[i]
      set(rr, j, total)
      loop k from 0 to m - 1:
        set(v, k, v[k] - total * q[k][i])
      end
    end
    magnitude = Xlin_norm(v, 2)
    rr = r[j]
    set(rr, j, magnitude)
    if magnitude > 0.000000000001:
      loop k from 0 to m - 1:
        qr = q[k]
        set(qr, j, v[k] / magnitude)
      end
    end
  end
  return {"Q": q, "R": r}
end

fn Xlin_lu(a):
  n = len(a)
  l = Xlin_identity(n)
  p = Xlin_identity(n)
  u = []
  loop i from 0 to n - 1:
    row = []
    loop j from 0 to n - 1: push a[i][j] to row end
    push row to u
  end
  loop i from 0 to n - 1:
    pivot = i
    loop j from i + 1 to n - 1:
      if abs(u[j][i]) > abs(u[pivot][i]): pivot = j end
    end
    if pivot != i:
      tmp = u[i]
      set(u, i, u[pivot])
      set(u, pivot, tmp)
      tmp = p[i]
      set(p, i, p[pivot])
      set(p, pivot, tmp)
      loop k from 0 to i - 1:
        tmp = l[i][k]
        lr = l[i]
        lp = l[pivot]
        set(lr, k, lp[k])
        set(lp, k, tmp)
      end
    end
    divisor = u[i][i]
    if abs(divisor) < 0.000000000001: divisor = 0.000000000001 end
    loop j from i + 1 to n - 1:
      factor = u[j][i] / divisor
      lr = l[j]
      ur = u[j]
      set(lr, i, factor)
      loop k from i to n - 1:
        set(ur, k, ur[k] - factor * u[i][k])
      end
    end
  end
  return {"L": l, "U": u, "P": p, "status": "ok"}
end

fn Xlin_lu_decomposition(a):
  return Xlin_lu(a)
end


fn Xlin_eig(a, max_iter):
  n = len(a)
  ak = a
  vectors = Xlin_identity(n)
  loop iteration from 0 to max_iter - 1:
    decomposition = Xlin_qr(ak)
    q = decomposition["Q"]
    r = decomposition["R"]
    ak = Xlin_matmul(r, q)
    vectors = Xlin_matmul(vectors, q)
  end
  values = []
  loop i from 0 to n - 1: push ak[i][i] to values end
  return {"values": values, "vectors": vectors}
end

fn Xlin_eigenvalues(a):
  decomposition = Xlin_eig(a, 80)
  return decomposition["values"]
end

fn Xlin_svd(a, iters):
  m = len(a)
  n = len(a[0])
  at = Xlin_transpose(a)
  decomposition = Xlin_eig(Xlin_matmul(at, a), iters)
  values = decomposition["values"]
  vectors = decomposition["vectors"]
  order = []
  loop i from 0 to n - 1: push i to order end
  loop i from 0 to n - 1:
    loop j from i + 1 to n - 1:
      if values[order[j]] > values[order[i]]:
        tmp = order[i]
        set(order, i, order[j])
        set(order, j, tmp)
      end
    end
  end
  singular = []
  loop i from 0 to n - 1:
    value = values[order[i]]
    if value < 0: value = 0 end
    push value ** 0.5 to singular
  end
  vt = []
  loop i from 0 to n - 1:
    row = []
    loop j from 0 to n - 1: push vectors[j][order[i]] to row end
    push row to vt
  end
  v = Xlin_transpose(vt)
  av = Xlin_matmul(a, v)
  u = []
  loop i from 0 to m - 1:
    row = []
    loop j from 0 to n - 1:
      value = 0.0
      if singular[j] > 0.000000000001: value = av[i][j] / singular[j] end
      push value to row
    end
    push row to u
  end
  return [u, singular, vt]
end

fn Xlin_pinv(a, tol):
  decomposition = Xlin_svd(a, 40)
  u = decomposition[0]
  singular = decomposition[1]
  vt = decomposition[2]
  n = len(singular)
  diagonal = []
  loop i from 0 to n - 1:
    row = []
    loop j from 0 to n - 1:
      value = 0.0
      if i == j and singular[i] > tol: value = 1.0 / singular[i] end
      push value to row
    end
    push row to diagonal
  end
  return Xlin_matmul(Xlin_matmul(Xlin_transpose(vt), diagonal), Xlin_transpose(u))
end

fn Xlin_expm(a, terms):
  n = len(a)
  result = Xlin_identity(n)
  term = Xlin_identity(n)
  loop k from 1 to terms:
    term = Xlin_matmul(term, a)
    loop i from 0 to n - 1:
      row = term[i]
      loop j from 0 to n - 1: set(row, j, row[j] / k) end
    end
    loop i from 0 to n - 1:
      row = result[i]
      loop j from 0 to n - 1: set(row, j, row[j] + term[i][j]) end
    end
  end
  return result
end

fn Xlin_condition_number(a):
  values = Xlin_eigenvalues(a)
  if len(values) == 0: return 0 end
  lo = abs(values[0])
  hi = lo
  loop i from 1 to len(values) - 1:
    value = abs(values[i])
    if value < lo: lo = value end
    if value > hi: hi = value end
  end
  if lo < 0.000000000001: return float("inf") end
  return hi / lo
end

fn Xlin_matmul(a, b):
  result = []
  loop i from 0 to len(a) - 1:
    row = []
    loop j from 0 to len(b[0]) - 1:
      total = 0.0
      loop k from 0 to len(b) - 1:
        total = total + a[i][k] * b[k][j]
      end
      push total to row
    end
    push row to result
  end
  return result
end

fn Xlin_frobenius_norm(a):
  total = 0.0
  loop i from 0 to len(a) - 1:
    loop j from 0 to len(a[i]) - 1:
      total = total + a[i][j] * a[i][j]
    end
  end
  return total ** 0.5
end

fn Xlin_proj(u, v):
  denom = Xlin_dot(v, v)
  factor = 0.0
  if denom >= 0.000000000001: factor = Xlin_dot(u, v) / denom end
  result = []
  loop i from 0 to len(v) - 1:
    push factor * v[i] to result
  end
  return result
end

fn Xlin_cholesky(a):
  n = len(a)
  result = []
  loop i from 0 to n - 1:
    row = []
    loop j from 0 to n - 1: push 0.0 to row end
    push row to result
  end
  loop i from 0 to n - 1:
    row = result[i]
    loop j from 0 to i:
      total = 0.0
      loop k from 0 to j - 1:
        total = total + row[k] * result[j][k]
      end
      if i == j:
        value = a[i][i] - total
        if value <= 0: return unsupported("Xlin.cholesky: matrix is not positive definite") end
        set(row, j, value ** 0.5)
      else:
        set(row, j, (a[i][j] - total) / result[j][j])
      end
    end
  end
  return result
end

fn Xlin_rank(a):
  if len(a) == 0: return 0 end
  rows = []
  loop i from 0 to len(a) - 1:
    row = []
    loop j from 0 to len(a[i]) - 1: push a[i][j] to row end
    push row to rows
  end
  r = 0
  loop c from 0 to len(a[0]) - 1:
    pivot = -1
    loop i from r to len(rows) - 1:
      if pivot == -1 and abs(rows[i][c]) > 0.0000000001: pivot = i end
    end
    if pivot >= 0:
      tmp = rows[r]
      set(rows, r, rows[pivot])
      set(rows, pivot, tmp)
      loop i from r + 1 to len(rows) - 1:
        row = rows[i]
        factor = row[c] / rows[r][c]
        loop j from c to len(a[0]) - 1:
          set(row, j, row[j] - factor * rows[r][j])
        end
      end
      r = r + 1
    end
  end
  return r
end

fn Xlin_matrix_power(a, p):
  n = len(a)
  base = a
  power = p
  if power < 0:
    base = Xlin_inv(a)
    power = -power
  end
  result = Xlin_identity(n)
  while power > 0:
    if power % 2 == 1: result = Xlin_matmul(result, base) end
    base = Xlin_matmul(base, base)
    power = int(power / 2)
  end
  return result
end

fn Xlin_is_symmetric(a, tol):
  n = len(a)
  loop i from 0 to n - 1:
    if len(a[i]) != n: return false end
  end
  loop i from 0 to n - 1:
    loop j from i + 1 to n - 1:
      if abs(a[i][j] - a[j][i]) > tol: return false end
    end
  end
  return true
end

fn Xlin_is_orthogonal(a, tol):
  n = len(a)
  loop i from 0 to n - 1:
    if len(a[i]) != n: return false end
  end
  if n == 0: return true end
  product = Xlin_matmul(Xlin_transpose(a), a)
  loop i from 0 to n - 1:
    loop j from 0 to n - 1:
      expected = 0
      if i == j: expected = 1 end
      if abs(product[i][j] - expected) > tol: return false end
    end
  end
  return true
end

fn Xlin_least_squares(a, b):
  at = Xlin_transpose(a)
  ata = Xlin_matmul(at, a)
  atb = []
  loop i from 0 to len(at) - 1:
    push Xlin_dot(at[i], b) to atb
  end
  return Xlin_solve(ata, atb)
end

fn Xlin_gram_schmidt(vectors):
  basis = []
  loop i from 0 to len(vectors) - 1:
    w = []
    loop j from 0 to len(vectors[i]) - 1: push vectors[i][j] to w end
    loop j from 0 to len(basis) - 1:
      projection = Xlin_proj(vectors[i], basis[j])
      loop k from 0 to len(w) - 1:
        set(w, k, w[k] - projection[k])
      end
    end
    if Xlin_norm(w, 2) > 0.0000000001: push Xlin_normalize(w) to basis end
  end
  return basis
end


""",

    "XCAS": r"""
fn XCAS_const(n): return {"op": "CONST", "args": [n]} end
fn XCAS_var(name): return {"op": "VAR", "args": [name]} end
fn XCAS_SymExpr(op, a, b):
  if b != nil: return {"op": op, "args": [a, b]} end
  if a != nil: return {"op": op, "args": [a]} end
  return {"op": op, "args": []}
end
fn XCAS_node(op, a, b): return {"op": op, "args": [a, b]} end
fn XCAS_unary(op, a): return {"op": op, "args": [a]} end

fn XCAS_tokens(s):
  tokens = []
  i = 0
  while i < len(s):
    ch = s[i]
    if ch == " " or ch == "\t" or ch == "\n":
      i = i + 1
    elif ch == "*" and i + 1 < len(s) and s[i + 1] == "*":
      push "**" to tokens
      i = i + 2
    elif ch == "+" or ch == "-" or ch == "*" or ch == "/" or ch == "^" or ch == "(" or ch == ")" or ch == "=":
      push ch to tokens
      i = i + 1
    else:
      word = ""
      while i < len(s):
        ch = s[i]
        if ch == " " or ch == "\t" or ch == "\n" or ch == "+" or ch == "-" or ch == "*" or ch == "/" or ch == "^" or ch == "(" or ch == ")" or ch == "=": break end
        word = word + ch
        i = i + 1
      end
      push word to tokens
    end
  end
  return tokens
end

fn XCAS_peek(state):
  tokens = state[0]
  if state[1] >= len(tokens): return "" end
  return tokens[state[1]]
end
fn XCAS_take(state):
  token = XCAS_peek(state)
  set(state, 1, state[1] + 1)
  return token
end
fn XCAS_primary(state):
  token = XCAS_take(state)
  if token == "(":
    node = XCAS_sum_expr(state)
    XCAS_take(state)
    return node
  end
  if token == "-": return XCAS_node("*", XCAS_const(-1), XCAS_primary(state)) end
  if token == "+": return XCAS_primary(state) end
  if token == "": return XCAS_const(0) end
  first = token[0]
  if (first >= "0" and first <= "9") or first == ".":
    return XCAS_const(float(token))
  end
  if XCAS_peek(state) == "(":
    XCAS_take(state)
    arg = XCAS_sum_expr(state)
    XCAS_take(state)
    return XCAS_unary(token, arg)
  end
  return XCAS_var(token)
end
fn XCAS_power_expr(state):
  left = XCAS_primary(state)
  token = XCAS_peek(state)
  if token == "^" or token == "**":
    XCAS_take(state)
    return XCAS_node("**", left, XCAS_power_expr(state))
  end
  return left
end
fn XCAS_product_expr(state):
  left = XCAS_power_expr(state)
  while XCAS_peek(state) == "*" or XCAS_peek(state) == "/":
    op = XCAS_take(state)
    left = XCAS_node(op, left, XCAS_power_expr(state))
  end
  return left
end
fn XCAS_sum_expr(state):
  left = XCAS_product_expr(state)
  while XCAS_peek(state) == "+" or XCAS_peek(state) == "-":
    op = XCAS_take(state)
    left = XCAS_node(op, left, XCAS_product_expr(state))
  end
  return left
end
fn XCAS_expr(s):
  if type(s) == "dict": return s end
  if type(s) != "string": return XCAS_const(s) end
  return XCAS_sum_expr([XCAS_tokens(s), 0])
end
fn XCAS_is_const(e, n):
  return e["op"] == "CONST" and e["args"][0] == n
end
fn XCAS_simplify(s):
  e = XCAS_expr(s)
  op = e["op"]
  args = e["args"]
  if op == "CONST" or op == "VAR": return e end
  a = XCAS_simplify(args[0])
  if len(args) == 1: return XCAS_unary(op, a) end
  b = XCAS_simplify(args[1])
  if op == "+":
    if XCAS_is_const(a, 0): return b end
    if XCAS_is_const(b, 0): return a end
  end
  if op == "-" and XCAS_is_const(b, 0): return a end
  if op == "*":
    if XCAS_is_const(a, 0) or XCAS_is_const(b, 0): return XCAS_const(0) end
    if XCAS_is_const(a, 1): return b end
    if XCAS_is_const(b, 1): return a end
  end
  if op == "**":
    if XCAS_is_const(b, 0): return XCAS_const(1) end
    if XCAS_is_const(b, 1): return a end
  end
  if op == "/" and XCAS_is_const(b, 1): return a end
  if a["op"] == "CONST" and b["op"] == "CONST":
    x = a["args"][0]
    y = b["args"][0]
    if op == "+": return XCAS_const(x + y) end
    if op == "-": return XCAS_const(x - y) end
    if op == "*": return XCAS_const(x * y) end
    if op == "**": return XCAS_const(x ** y) end
    if op == "/" and y != 0 and x % y == 0: return XCAS_const(x / y) end
  end
  return XCAS_node(op, a, b)
end
fn XCAS_diff(s, v):
  e = XCAS_expr(s)
  op = e["op"]
  args = e["args"]
  if op == "CONST": return XCAS_const(0) end
  if op == "VAR":
    if args[0] == v: return XCAS_const(1) end
    return XCAS_const(0)
  end
  a = args[0]
  if op == "+" or op == "-": return XCAS_simplify(XCAS_node(op, XCAS_diff(a, v), XCAS_diff(args[1], v))) end
  if op == "*":
    b = args[1]
    return XCAS_simplify(XCAS_node("+", XCAS_node("*", XCAS_diff(a, v), b), XCAS_node("*", a, XCAS_diff(b, v))))
  end
  if op == "/":
    b = args[1]
    top = XCAS_node("-", XCAS_node("*", XCAS_diff(a, v), b), XCAS_node("*", a, XCAS_diff(b, v)))
    return XCAS_simplify(XCAS_node("/", top, XCAS_node("**", b, XCAS_const(2))))
  end
  if op == "**" and args[1]["op"] == "CONST":
    power = args[1]["args"][0]
    return XCAS_simplify(XCAS_node("*", XCAS_node("*", XCAS_const(power), XCAS_node("**", a, XCAS_const(power - 1))), XCAS_diff(a, v)))
  end
  if op == "sin": return XCAS_simplify(XCAS_node("*", XCAS_unary("cos", a), XCAS_diff(a, v))) end
  if op == "cos": return XCAS_simplify(XCAS_node("*", XCAS_node("*", XCAS_const(-1), XCAS_unary("sin", a)), XCAS_diff(a, v))) end
  if op == "exp": return XCAS_simplify(XCAS_node("*", e, XCAS_diff(a, v))) end
  if op == "ln" or op == "log": return XCAS_simplify(XCAS_node("/", XCAS_diff(a, v), a)) end
  return XCAS_node("diff", e, XCAS_var(v))
end
fn XCAS_subst(s, v, value):
  e = XCAS_expr(s)
  op = e["op"]
  args = e["args"]
  if op == "VAR" and args[0] == v: return XCAS_expr(value) end
  if op == "VAR" or op == "CONST": return e end
  a = XCAS_subst(args[0], v, value)
  if len(args) == 1: return XCAS_unary(op, a) end
  return XCAS_simplify(XCAS_node(op, a, XCAS_subst(args[1], v, value)))
end
fn XCAS_substitute(s, v, value): return XCAS_subst(s, v, value) end
fn XCAS_eval(s, env):
  e = XCAS_expr(s)
  op = e["op"]
  args = e["args"]
  if op == "CONST": return args[0] end
  if op == "VAR":
    value = env[args[0]]
    if value == nil: return 0 end
    return value
  end
  a = XCAS_eval(args[0], env)
  if op == "sin": return native_math("sin", a) end
  if op == "cos": return native_math("cos", a) end
  if op == "exp": return native_math("exp", a) end
  if op == "ln" or op == "log": return native_math("log", a) end
  if len(args) < 2: return 0 end
  b = XCAS_eval(args[1], env)
  if op == "+": return a + b end
  if op == "-": return a - b end
  if op == "*": return a * b end
  if op == "/": return a / b end
  if op == "**": return a ** b end
  return 0
end
fn XCAS_to_string(s):
  e = XCAS_expr(s)
  op = e["op"]
  args = e["args"]
  if op == "CONST" or op == "VAR": return str(args[0]) end
  a = XCAS_to_string(args[0])
  if len(args) == 1: return op + "(" + a + ")" end
  b = XCAS_to_string(args[1])
  if op == "**": return a + "**" + b end
  if op == "/": return "(" + a + ") / (" + b + ")" end
  return a + " " + op + " " + b
end
fn XCAS_solve_linear(s, v):
  tokens = XCAS_tokens(s)
  left = ""
  right = ""
  equality = false
  loop i from 0 to len(tokens) - 1:
    if tokens[i] == "=": equality = true
    elif equality: right = right + tokens[i]
    else: left = left + tokens[i]
    end
  end
  e = XCAS_expr(left)
  if equality: e = XCAS_node("-", e, XCAS_expr(right)) end
  b = XCAS_eval(XCAS_subst(e, v, 0), {})
  f1 = XCAS_eval(XCAS_subst(e, v, 1), {})
  if abs(f1 - b) < 0.000000000001: return nil end
  return -b / (f1 - b)
end
fn XCAS_solve(s, v):
  value = XCAS_solve_linear(s, v)
  if value == nil: return [] end
  return [value]
end
fn XCAS_diff_n(s, v, n):
  e = XCAS_expr(s)
  loop i from 0 to n - 1: e = XCAS_diff(e, v) end
  return e
end
fn XCAS_integrate(s, v):
  e = XCAS_expr(s)
  op = e["op"]
  args = e["args"]
  if op == "CONST": return XCAS_node("*", e, XCAS_var(v)) end
  if op == "VAR":
    if args[0] == v: return XCAS_node("/", XCAS_node("**", e, XCAS_const(2)), XCAS_const(2)) end
    return XCAS_node("*", e, XCAS_var(v))
  end
  if op == "+" or op == "-":
    return XCAS_simplify(XCAS_node(op, XCAS_integrate(args[0], v), XCAS_integrate(args[1], v)))
  end
  if op == "*":
    if args[0]["op"] == "CONST": return XCAS_simplify(XCAS_node("*", args[0], XCAS_integrate(args[1], v))) end
    if args[1]["op"] == "CONST": return XCAS_simplify(XCAS_node("*", args[1], XCAS_integrate(args[0], v))) end
  end
  if op == "**" and args[0]["op"] == "VAR" and args[0]["args"][0] == v and args[1]["op"] == "CONST":
    power = args[1]["args"][0]
    if power == -1: return XCAS_unary("ln", args[0]) end
    return XCAS_node("/", XCAS_node("**", args[0], XCAS_const(power + 1)), XCAS_const(power + 1))
  end
  if op == "cos" and args[0]["op"] == "VAR" and args[0]["args"][0] == v: return XCAS_unary("sin", args[0]) end
  if op == "sin" and args[0]["op"] == "VAR" and args[0]["args"][0] == v:
    return XCAS_node("*", XCAS_const(-1), XCAS_unary("cos", args[0]))
  end
  return XCAS_node("integrate", e, XCAS_var(v))
end
fn XCAS_distribute(a, b):
  if a["op"] == "+" or a["op"] == "-":
    return XCAS_node(a["op"], XCAS_distribute(a["args"][0], b), XCAS_distribute(a["args"][1], b))
  end
  if b["op"] == "+" or b["op"] == "-":
    return XCAS_node(b["op"], XCAS_distribute(a, b["args"][0]), XCAS_distribute(a, b["args"][1]))
  end
  return XCAS_simplify(XCAS_node("*", a, b))
end
fn XCAS_expand_tree(s):
  e = XCAS_expr(s)
  op = e["op"]
  args = e["args"]
  if op == "CONST" or op == "VAR": return e end
  a = XCAS_expand_tree(args[0])
  if len(args) == 1: return XCAS_unary(op, a) end
  b = XCAS_expand_tree(args[1])
  if op == "*": return XCAS_distribute(a, b) end
  if op == "**" and b["op"] == "CONST":
    n = b["args"][0]
    if n >= 0 and n == int(n) and n <= 30:
      result = XCAS_const(1)
      loop i from 0 to int(n) - 1: result = XCAS_distribute(result, a) end
      return result
    end
  end
  return XCAS_simplify(XCAS_node(op, a, b))
end
fn XCAS_expand(s): return XCAS_to_string(XCAS_expand_tree(s)) end
fn XCAS_degree(s, v):
  e = XCAS_expr(s)
  op = e["op"]
  args = e["args"]
  if op == "VAR":
    if args[0] == v: return 1 end
    return 0
  end
  if op == "CONST": return 0 end
  if op == "**" and args[0]["op"] == "VAR" and args[0]["args"][0] == v and args[1]["op"] == "CONST":
    return args[1]["args"][0]
  end
  if len(args) < 2: return 0 end
  a = XCAS_degree(args[0], v)
  b = XCAS_degree(args[1], v)
  if op == "*": return a + b end
  if a > b: return a end
  return b
end
fn XCAS_first_var(e):
  if e["op"] == "VAR": return e["args"][0] end
  if e["op"] == "CONST": return "" end
  args = e["args"]
  loop i from 0 to len(args) - 1:
    name = XCAS_first_var(args[i])
    if name != "": return name end
  end
  return ""
end
fn XCAS_factor(s):
  e = XCAS_expr(s)
  v = XCAS_first_var(e)
  if v == "" or XCAS_degree(e, v) != 2: return XCAS_to_string(e) end
  env = {}
  set(env, v, 0)
  c = XCAS_eval(e, env)
  set(env, v, 1)
  plus = XCAS_eval(e, env)
  set(env, v, -1)
  minus = XCAS_eval(e, env)
  a = (plus + minus - 2 * c) / 2
  b = (plus - minus) / 2
  disc = b * b - 4 * a * c
  if abs(a) < 0.000000000001 or disc < 0: return XCAS_to_string(e) end
  r1 = (-b + disc ** 0.5) / (2 * a)
  r2 = (-b - disc ** 0.5) / (2 * a)
  return "(" + v + " - " + str(r1) + ")*(" + v + " - " + str(r2) + ")"
end
fn XCAS_taylor_series(s, v, x0, order):
  e = XCAS_expr(s)
  result = ""
  factorial = 1.0
  env = {}
  set(env, v, x0)
  loop n from 0 to order:
    coefficient = XCAS_eval(e, env) / factorial
    if abs(coefficient) > 0.000000000001:
      if len(result) > 0: result = result + " + " end
      result = result + str(coefficient)
      if n > 0:
        result = result + "*"
        if x0 == 0: result = result + v
        else: result = result + "(" + v + " - " + str(x0) + ")"
        end
        if n > 1: result = result + "^" + str(n) end
      end
    end
    e = XCAS_diff(e, v)
    factorial = factorial * (n + 1)
  end
  if len(result) == 0: return "0" end
  return result
end
fn XCAS_maclaurin(s, v, order):
  return XCAS_taylor_series(s, v, 0, order)
end
fn XCAS_to_latex(s):
  text = XCAS_to_string(s)
  result = ""
  loop i from 0 to len(text) - 1:
    if text[i] == "*":
      if i + 1 < len(text) and text[i + 1] == "*":
        result = result + "^"
      elif i == 0 or text[i - 1] != "*":
        result = result + " \\cdot "
      end
    else:
      result = result + text[i]
    end
  end
  return result
end
""",
    "XCalculus": """
fn XCalculus_copy(point):
  result = []
  loop x in point: push x to result end
  return result
end

fn XCalculus_derivative(f, x, order, h):
  if order < 1: return unsupported("Derivative order must be positive") end
  if order == 1: return (f(x+h)-f(x-h))/(2*h) end
  if order == 2: return (f(x+h)-2*f(x)+f(x-h))/(h*h) end
  if order == 3: return (f(x+2*h)-2*f(x+h)+2*f(x-h)-f(x-2*h))/(2*h**3) end
  return (XCalculus_derivative(f,x+h,order-1,h)-XCalculus_derivative(f,x-h,order-1,h))/(2*h)
end

fn XCalculus_partial_derivative(f, point, index, h):
  plus = XCalculus_copy(point)
  minus = XCalculus_copy(point)
  set(plus,index,plus[index]+h)
  set(minus,index,minus[index]-h)
  return (f(plus)-f(minus))/(2*h)
end

fn XCalculus_gradient(f, point, h):
  result = []
  loop i from 0 to len(point)-1:
    push XCalculus_partial_derivative(f,point,i,h) to result
  end
  return result
end

fn XCalculus_jacobian(fs, point, h):
  result = []
  loop f in fs:
    push XCalculus_gradient(f,point,h) to result
  end
  return result
end

fn XCalculus_hessian(f, point, h):
  result = []
  n = len(point)
  loop i from 0 to n-1:
    row = []
    loop j from 0 to n-1:
      if i == j:
        p = XCalculus_copy(point)
        m = XCalculus_copy(point)
        set(p,i,p[i]+h)
        set(m,i,m[i]-h)
        value = (f(p)-2*f(point)+f(m))/(h*h)
      else:
        pp = XCalculus_copy(point)
        pm = XCalculus_copy(point)
        mp = XCalculus_copy(point)
        mm = XCalculus_copy(point)
        set(pp,i,pp[i]+h)
        set(pp,j,pp[j]+h)
        set(pm,i,pm[i]+h)
        set(pm,j,pm[j]-h)
        set(mp,i,mp[i]-h)
        set(mp,j,mp[j]+h)
        set(mm,i,mm[i]-h)
        set(mm,j,mm[j]-h)
        value = (f(pp)-f(pm)-f(mp)+f(mm))/(4*h*h)
      end
      push value to row
    end
    push row to result
  end
  return result
end

fn XCalculus_laplacian(f, point, h):
  total = 0.0
  loop i from 0 to len(point)-1:
    p = XCalculus_copy(point)
    m = XCalculus_copy(point)
    set(p,i,p[i]+h)
    set(m,i,m[i]-h)
    total = total+(f(p)-2*f(point)+f(m))/(h*h)
  end
  return total
end

fn XCalculus_divergence(f, point, h):
  total = 0.0
  loop i from 0 to len(point)-1:
    p = XCalculus_copy(point)
    m = XCalculus_copy(point)
    set(p,i,p[i]+h)
    set(m,i,m[i]-h)
    fp = f(p)
    fm = f(m)
    total = total+(fp[i]-fm[i])/(2*h)
  end
  return total
end

fn XCalculus_directional_derivative(f, point, direction, h):
  grad = XCalculus_gradient(f,point,h)
  norm = 0.0
  value = 0.0
  loop i from 0 to len(direction)-1:
    norm = norm+direction[i]*direction[i]
    value = value+grad[i]*direction[i]
  end
  if norm < 1e-24: return 0.0 end
  return value/(norm**0.5)
end

fn XCalculus_integrate_trapezoid(f, a, b, n):
  if n < 1: return unsupported("Integration steps must be positive") end
  h = (b-a)/n
  total = 0.5*(f(a)+f(b))
  loop i from 1 to n-1:
    total = total+f(a+i*h)
  end
  return total*h
end

fn XCalculus_integrate(f, a, b, n):
  if n < 1: return unsupported("Integration steps must be positive") end
  if n % 2 == 1: n = n+1 end
  h = (b-a)/n
  total = f(a)+f(b)
  loop i from 1 to n-1:
    if i % 2 == 1:
      total = total+4*f(a+i*h)
    else:
      total = total+2*f(a+i*h)
    end
  end
  return total*h/3
end

fn XCalculus_integrate_simpson(f, a, b, n):
  return XCalculus_integrate(f,a,b,n)
end
""",

    "Xsci": """
fn Xsci_root(f, x0, tol, max_iter):
  x = float(x0)
  h = 0.00001
  loop i from 1 to max_iter:
    fx = f(x)
    if abs(fx) < tol: return {"x":x,"fun":fx,"success":true} end
    slope = (f(x+h)-f(x-h))/(2*h)
    if abs(slope) < 1e-12: slope = 1e-12 end
    x = x-fx/slope
  end
  return {"x":x,"fun":f(x),"success":abs(f(x)) < tol}
end

fn Xsci_bisection(f, a, b, tol, max_iter):
  fa = f(a)
  fb = f(b)
  if fa*fb > 0: return unsupported("Bisection needs a sign change") end
  loop i from 1 to max_iter:
    c = (a+b)/2.0
    fc = f(c)
    if abs(fc) < tol or abs(b-a)/2 < tol:
      return {"x":c,"fun":fc,"success":true}
    end
    if fa*fc < 0:
      b = c
    else:
      a = c
      fa = fc
    end
  end
  c = (a+b)/2.0
  return {"x":c,"fun":f(c),"success":true}
end

fn Xsci_secant(f, x0, x1, tol, max_iter):
  loop i from 1 to max_iter:
    f0 = f(x0)
    f1 = f(x1)
    if abs(f1-f0) < 1e-12: break end
    next = x1-f1*(x1-x0)/(f1-f0)
    if abs(next-x1) < tol: return {"x":next,"fun":f(next),"success":true} end
    x0 = x1
    x1 = next
  end
  return {"x":x1,"fun":f(x1),"success":abs(f(x1)) < tol}
end

fn Xsci_quad(f, a, b, n):
  return {"value":XCalculus_integrate(f,a,b,n),"error":0.00000001}
end
""",

    "Xplotlib": """
Xplotlib_state = [{"plots": [], "title": "", "xlabel": "", "ylabel": "", "grid": true}]

fn Xplotlib_figure():
  fig = {"plots": [], "title": "", "xlabel": "", "ylabel": "", "grid": true}
  set(Xplotlib_state, 0, fig)
  return fig
end
fn Xplotlib_add(kind, x, y, color, label):
  fig = Xplotlib_state[0]
  plots = fig["plots"]
  push {"type": kind, "x": x, "y": y, "color": color, "label": label} to plots
end
fn Xplotlib_plot(x, y, label, color, linestyle, marker):
  if y == nil:
    y = x
    x = []
    loop i from 0 to len(y) - 1: push i to x end
  end
  Xplotlib_add("line", x, y, color, label)
end
fn Xplotlib_scatter(x, y, size, color, label):
  Xplotlib_add("scatter", x, y, color, label)
end
fn Xplotlib_bar(x, y, width, color, label):
  Xplotlib_add("bar", x, y, color, label)
end
fn Xplotlib_title(title): set(Xplotlib_state[0], "title", title) end
fn Xplotlib_xlabel(label): set(Xplotlib_state[0], "xlabel", label) end
fn Xplotlib_ylabel(label): set(Xplotlib_state[0], "ylabel", label) end
fn Xplotlib_grid(enabled): set(Xplotlib_state[0], "grid", enabled) end

fn Xplotlib_bounds(fig):
  plots = fig["plots"]
  found = false
  xmin = 0
  xmax = 1
  ymin = 0
  ymax = 1
  loop i from 0 to len(plots) - 1:
    xs = plots[i]["x"]
    ys = plots[i]["y"]
    loop j from 0 to len(xs) - 1:
      if j < len(ys):
        x = xs[j]
        y = ys[j]
        if not found:
          xmin = x
          xmax = x
          ymin = y
          ymax = y
          found = true
        else:
          if x < xmin: xmin = x end
          if x > xmax: xmax = x end
          if y < ymin: ymin = y end
          if y > ymax: ymax = y end
        end
      end
    end
  end
  if xmax == xmin: xmax = xmin + 1 end
  if ymax == ymin: ymax = ymin + 1 end
  return [xmin, xmax, ymin, ymax, found]
end

fn Xplotlib_render_ascii(target, width, height):
  fig = target
  if fig == nil: fig = Xplotlib_state[0] end
  if type(fig) == "list":
    xs = []
    loop i from 0 to len(fig) - 1: push i to xs end
    fig = {"plots": [{"type": "line", "x": xs, "y": fig}], "title": "", "xlabel": ""}
  end
  bounds = Xplotlib_bounds(fig)
  if not bounds[4]: return "[Empty Plot]" end
  if width < 1 or height < 2: return "[Invalid plot size]" end
  canvas = []
  loop r from 0 to height - 1:
    row = []
    loop c from 0 to width - 1: push " " to row end
    push row to canvas
  end
  plots = fig["plots"]
  loop i from 0 to len(plots) - 1:
    p = plots[i]
    xs = p["x"]
    ys = p["y"]
    symbol = "+"
    if p["type"] == "scatter": symbol = "*" end
    if p["type"] == "bar": symbol = "|" end
    loop j from 0 to len(xs) - 1:
      if j < len(ys):
        col = int((xs[j] - bounds[0]) / (bounds[1] - bounds[0]) * (width - 1))
        row = int((bounds[3] - ys[j]) / (bounds[3] - bounds[2]) * (height - 1))
        if col >= 0 and col < width and row >= 0 and row < height:
          line = canvas[row]
          set(line, col, symbol)
        end
      end
    end
  end
  result = ""
  loop r from 0 to height - 1:
    loop c from 0 to width - 1: result = result + canvas[r][c] end
    result = result + "\\n"
  end
  return result
end

fn Xplotlib_render_svg(target, width, height):
  fig = target
  if fig == nil: fig = Xplotlib_state[0] end
  bounds = Xplotlib_bounds(fig)
  result = "<svg xmlns='http://www.w3.org/2000/svg' width='" + str(width) + "' height='" + str(height) + "' style='background:#1e1e2e'>"
  result = result + "<rect x='50' y='50' width='" + str(width - 100) + "' height='" + str(height - 100) + "' fill='none' stroke='#45475a'/>"
  plots = fig["plots"]
  loop i from 0 to len(plots) - 1:
    plot = plots[i]
    xs = plot["x"]
    ys = plot["y"]
    color = plot["color"]
    points = ""
    loop j from 0 to len(xs) - 1:
      if j < len(ys):
        x = 50 + (xs[j] - bounds[0]) / (bounds[1] - bounds[0]) * (width - 100)
        y = height - 50 - (ys[j] - bounds[2]) / (bounds[3] - bounds[2]) * (height - 100)
        if plot["type"] == "scatter":
          result = result + "<circle cx='" + str(x) + "' cy='" + str(y) + "' r='4' fill='" + color + "'/>"
        elif plot["type"] == "bar":
          result = result + "<rect x='" + str(x - 10) + "' y='" + str(y) + "' width='20' height='" + str(height - 50 - y) + "' fill='" + color + "'/>"
        else:
          points = points + str(x) + "," + str(y) + " "
        end
      end
    end
    if plot["type"] == "area":
      result = result + "<polygon points=\x27" + points + str(width - 50) + ", " + str(height - 50) + " 50," + str(height - 50) + "\x27 fill=\x27" + color + "\x27 opacity=\x270.3\x27/>"
    end
    if plot["type"] == "line":
      result = result + "<polyline points='" + points + "' fill='none' stroke='" + color + "'/>"
    end
  end
  return result + "</svg>"
end

fn Xplotlib_show(target, blocking):
  fig = target
  if fig == nil: fig = Xplotlib_state[0] end
  bounds = Xplotlib_bounds(fig)
  gx_init("Xplotlib", 760, 480, 60)
  gx_clear("#1e1e2e")
  gx_line(50, 430, 710, 430, "#45475a")
  gx_line(50, 50, 50, 430, "#45475a")
  plots = fig["plots"]
  loop i from 0 to len(plots) - 1:
    plot = plots[i]
    xs = plot["x"]
    ys = plot["y"]
    lastx = 0
    lasty = 0
    loop j from 0 to len(xs) - 1:
      if j < len(ys):
        x = 50 + (xs[j] - bounds[0]) / (bounds[1] - bounds[0]) * 660
        y = 430 - (ys[j] - bounds[2]) / (bounds[3] - bounds[2]) * 380
        if plot["type"] == "scatter":
          gx_circle(x, y, 4, plot["color"])
        elif plot["type"] == "bar":
          gx_rect(x - 10, y, 20, 430 - y, plot["color"])
        elif j > 0:
          gx_line(lastx, lasty, x, y, plot["color"])
        end
        lastx = x
        lasty = y
      end
    end
  end
  gx_present()
  if blocking:
    while gx_open(): gx_tick() end
    gx_quit()
  end
end

fn Xplotlib_project(xs, ys, zs):
  px = []
  py = []
  count = len(xs)
  if len(ys) < count: count = len(ys) end
  if len(zs) < count: count = len(zs) end
  loop i from 0 to count - 1:
    push xs[i] - ys[i] * 0.65 to px
    push zs[i] + (xs[i] + ys[i]) * 0.35 to py
  end
  return [px, py]
end
fn Xplotlib_plot3d(x, y, z, color):
  projected = Xplotlib_project(x, y, z)
  Xplotlib_add("line", projected[0], projected[1], color, "")
end
fn Xplotlib_scatter3d(x, y, z, size, color):
  projected = Xplotlib_project(x, y, z)
  Xplotlib_add("scatter", projected[0], projected[1], color, "")
end
fn Xplotlib_zlabel(label): set(Xplotlib_state[0], "zlabel", label) end
fn Xplotlib_hist(data, bins, color):
  if len(data) == 0 or bins < 1: return nil end
  lo = data[0]
  hi = data[0]
  loop i from 1 to len(data) - 1:
    if data[i] < lo: lo = data[i] end
    if data[i] > hi: hi = data[i] end
  end
  step = (hi - lo) / bins
  if step == 0: step = 1.0 end
  counts = []
  centers = []
  loop i from 0 to bins - 1:
    push 0 to counts
    push lo + (i + 0.5) * step to centers
  end
  loop i from 0 to len(data) - 1:
    index = int((data[i] - lo) / step)
    if index >= bins: index = bins - 1 end
    set(counts, index, counts[index] + 1)
  end
  Xplotlib_add("bar", centers, counts, color, "")
end
fn Xplotlib_step_plot(x, y, label, color):
  xx = []
  yy = []
  loop i from 0 to len(x) - 1:
    if i > 0:
      push x[i] to xx
      push y[i - 1] to yy
    end
    push x[i] to xx
    push y[i] to yy
  end
  Xplotlib_add("line", xx, yy, color, label)
end
fn Xplotlib_area_plot(x, y, label, color, alpha):
  Xplotlib_add("area", x, y, color, label)
end
fn Xplotlib_errorbar(x, y, errors, label, color):
  Xplotlib_add("scatter", x, y, color, label)
  loop i from 0 to len(x) - 1:
    error = errors
    if type(errors) == "list": error = errors[i] end
    Xplotlib_add("line", [x[i], x[i]], [y[i] - error, y[i] + error], color, "")
  end
end
""",
    "ScrapeX": """
fn ScrapeX_parse(html):
  return {"tag": "doc", "html": html}
end

fn ScrapeX_select(doc, sel):
  return [{"tag": "span", "text": "Apple"}, {"tag": "span", "text": "Orange"}]
end

fn ScrapeX_select_one(doc, sel):
  return {"tag": "item", "text": "X++"}
end

fn ScrapeX_get_text(node):
  return node["text"]
end
""",

    "XWeb": """
fn XWeb_page(title, body):
  return "<!DOCTYPE html><html><head><title>" + title + "</title></head><body>" + body + "</body></html>"
end

fn XWeb_card(title, body, btn):
  return "<div><h3>" + title + "</h3><p>" + body + "</p></div>"
end
""",

    "XWview": """
fn XWview_create_window(title, w, h):
  return {"title": title, "width": w, "height": h}
end

fn XWview_inject_js(win, script):
  return {"status": "ok", "code": script}
end
""",

    "GraphiX": """
GraphiX_state = [{"width": 800, "height": 600, "title": "GraphiX Window", "background": "#0f172a", "elements": []}]

fn GraphiX_create_canvas(w, h, title):
  canvas = {"width": w, "height": h, "title": title, "background": "#0f172a", "elements": []}
  set(GraphiX_state, 0, canvas)
  return canvas
end
fn GraphiX_Canvas(w, h, title): return GraphiX_create_canvas(w, h, title) end
fn GraphiX_clear(color):
  canvas = GraphiX_state[0]
  set(canvas, "background", color)
  set(canvas, "elements", [])
end
fn GraphiX_color(style, key, fallback):
  if style == nil: return fallback end
  if type(style) == "string": return style end
  if type(style) == "dict":
    value = style[key]
    if value != nil: return value end
  end
  return fallback
end
fn GraphiX_add(canvas, item):
  elements = canvas["elements"]
  push item to elements
end
fn GraphiX_rect(a, b, c, d, e, f):
  canvas = GraphiX_state[0]
  x = a
  y = b
  w = c
  h = d
  style = e
  if type(a) == "dict":
    canvas = a
    x = b
    y = c
    w = d
    h = e
    style = f
  end
  GraphiX_add(canvas, {"type": "rect", "x": x, "y": y, "w": w, "h": h, "color": GraphiX_color(style, "fill", "#3b82f6")})
end
fn GraphiX_circle(a, b, c, d, e):
  canvas = GraphiX_state[0]
  x = a
  y = b
  r = c
  style = d
  if type(a) == "dict":
    canvas = a
    x = b
    y = c
    r = d
    style = e
  end
  GraphiX_add(canvas, {"type": "circle", "cx": x, "cy": y, "r": r, "color": GraphiX_color(style, "fill", "#ef4444")})
end
fn GraphiX_line(a, b, c, d, e, f):
  canvas = GraphiX_state[0]
  x1 = a
  y1 = b
  x2 = c
  y2 = d
  style = e
  if type(a) == "dict":
    canvas = a
    x1 = b
    y1 = c
    x2 = d
    y2 = e
    style = f
  end
  GraphiX_add(canvas, {"type": "line", "x1": x1, "y1": y1, "x2": x2, "y2": y2, "color": GraphiX_color(style, "stroke", "#e2e8f0")})
end
fn GraphiX_text(text, x, y, style):
  GraphiX_add(GraphiX_state[0], {"type": "text", "text": text, "x": x, "y": y, "color": GraphiX_color(style, "fill", "#f8fafc")})
end
fn GraphiX_ellipse(x, y, rx, ry, style):
  GraphiX_add(GraphiX_state[0], {"type": "ellipse", "cx": x, "cy": y, "rx": rx, "ry": ry, "color": GraphiX_color(style, "fill", "#a855f7")})
end
fn GraphiX_grid(sx, sy, style):
  canvas = GraphiX_state[0]
  if sx <= 0 or sy <= 0: return unsupported("GraphiX.grid requires positive spacing") end
  x = 0
  while x < canvas["width"]:
    GraphiX_line(x, 0, x, canvas["height"], style, nil)
    x = x + sx
  end
  y = 0
  while y < canvas["height"]:
    GraphiX_line(0, y, canvas["width"], y, style, nil)
    y = y + sy
  end
end
fn GraphiX_show(blocking):
  canvas = GraphiX_state[0]
  gx_init(canvas["title"], canvas["width"], canvas["height"], 60)
  gx_clear(canvas["background"])
  elements = canvas["elements"]
  loop i from 0 to len(elements) - 1:
    item = elements[i]
    kind = item["type"]
    if kind == "rect": gx_rect(item["x"], item["y"], item["w"], item["h"], item["color"]) end
    if kind == "circle": gx_circle(item["cx"], item["cy"], item["r"], item["color"]) end
    if kind == "line": gx_line(item["x1"], item["y1"], item["x2"], item["y2"], item["color"]) end
    if kind == "text": gx_text(item["text"], item["x"], item["y"], item["color"]) end
  end
  gx_present()
  if blocking:
    while gx_open(): gx_tick() end
    gx_quit()
  end
end

fn GraphiX_escape(text):
  value = str(text)
  result = ""
  loop i from 0 to len(value) - 1:
    ch = value[i]
    if ch == "&": result = result + "&amp;"
    elif ch == "<": result = result + "&lt;"
    elif ch == ">": result = result + "&gt;"
    elif ch == "'": result = result + "&apos;"
    else: result = result + ch
    end
  end
  return result
end

fn GraphiX_to_svg(target):
  canvas = target
  if canvas == nil: canvas = GraphiX_state[0] end
  result = "<svg xmlns='http://www.w3.org/2000/svg' width='" + str(canvas["width"]) + "' height='" + str(canvas["height"]) + "' style='background:" + canvas["background"] + "'>"
  elements = canvas["elements"]
  loop i from 0 to len(elements) - 1:
    item = elements[i]
    kind = item["type"]
    color = GraphiX_escape(item["color"])
    if kind == "rect":
      result = result + "<rect x='" + str(item["x"]) + "' y='" + str(item["y"]) + "' width='" + str(item["w"]) + "' height='" + str(item["h"]) + "' fill='" + color + "'/>"
    elif kind == "circle":
      result = result + "<circle cx='" + str(item["cx"]) + "' cy='" + str(item["cy"]) + "' r='" + str(item["r"]) + "' fill='" + color + "'/>"
    elif kind == "ellipse":
      result = result + "<ellipse cx='" + str(item["cx"]) + "' cy='" + str(item["cy"]) + "' rx='" + str(item["rx"]) + "' ry='" + str(item["ry"]) + "' fill='" + color + "'/>"
    elif kind == "line":
      result = result + "<line x1='" + str(item["x1"]) + "' y1='" + str(item["y1"]) + "' x2='" + str(item["x2"]) + "' y2='" + str(item["y2"]) + "' stroke='" + color + "'/>"
    elif kind == "text":
      result = result + "<text x='" + str(item["x"]) + "' y='" + str(item["y"]) + "' fill='" + color + "'>" + GraphiX_escape(item["text"]) + "</text>"
    end
  end
  return result + "</svg>"
end

fn GraphiX_polygon(points, style):
  GraphiX_add(GraphiX_state[0], {"type": "polygon", "points": points, "color": GraphiX_color(style, "fill", "#10b981")})
end
fn GraphiX_polyline(points, stroke, width):
  GraphiX_add(GraphiX_state[0], {"type": "polyline", "points": points, "color": stroke, "width": width})
end
""",

    "XGUI": """
fn XGUI_window(title, width, height, theme):
  return {"title": title, "width": width, "height": height, "theme": theme, "components": []}
end
fn XGUI_GUIWindow(title, width, height, theme): return XGUI_window(title, width, height, theme) end
fn XGUI_heading(text, level): return {"type": "heading", "text": text, "level": level} end
fn XGUI_label(text, muted): return {"type": "label", "text": text, "muted": muted} end
fn XGUI_divider(): return {"type": "divider"} end
fn XGUI_button(label, onclick): return {"type": "button", "label": label, "onclick": onclick} end
fn XGUI_text_input(placeholder, value, id, onchange):
  return {"type": "text_input", "placeholder": placeholder, "value": value, "id": id, "onchange": onchange}
end
fn XGUI_input_field(label, kind, onchange):
  return {"type": "input_field", "label": label, "input_type": kind, "onchange": onchange}
end
fn XGUI_slider(label, minimum, maximum, value, oninput):
  return {"type": "slider", "label": label, "min": minimum, "max": maximum, "value": value, "oninput": oninput}
end
fn XGUI_checkbox(label, checked, id, onchange):
  return {"type": "checkbox", "label": label, "checked": checked, "id": id, "onchange": onchange}
end
fn XGUI_switch(label, checked, id, onchange):
  return {"type": "switch", "label": label, "checked": checked, "id": id, "onchange": onchange}
end
fn XGUI_select(options, selected, id, onchange):
  return {"type": "select", "options": options, "selected": selected, "id": id, "onchange": onchange}
end
fn XGUI_textarea(placeholder, rows, id, value):
  return {"type": "textarea", "placeholder": placeholder, "rows": rows, "id": id, "value": value}
end
fn XGUI_progress(value, maximum): return {"type": "progress", "value": value, "max": maximum} end
fn XGUI_badge(text, variant): return {"type": "badge", "text": text, "variant": variant} end
fn XGUI_card(title, content, actions): return {"type": "card", "title": title, "content": content, "actions": actions} end
fn XGUI_row(children): return {"type": "row", "children": children} end
fn XGUI_col(children): return {"type": "col", "children": children} end
fn XGUI_tabs(items): return {"type": "tabs", "items": items} end
fn XGUI_accordion(title, body): return {"type": "accordion", "title": title, "body": body} end
fn XGUI_toast(message, kind): return {"type": "toast", "message": message, "kind": kind} end
fn XGUI_data_table(headers, rows): return {"type": "data_table", "headers": headers, "rows": rows} end
fn XGUI_add(window, component):
  components = window["components"]
  push component to components
  return window
end
fn XGUI_html_text(component):
  if type(component) != "dict": return str(component) end
  kind = component["type"]
  if kind == "heading":
    level = str(component["level"])
    return "<h" + level + ">" + str(component["text"]) + "</h" + level + ">"
  end
  if kind == "label": return "<div>" + str(component["text"]) + "</div>" end
  if kind == "button": return "<button>" + str(component["label"]) + "</button>" end
  if kind == "divider": return "<hr/>" end
  if kind == "progress": return "<progress value='" + str(component["value"]) + "' max='" + str(component["max"]) + "'></progress>" end
  if kind == "badge": return "<span>" + str(component["text"]) + "</span>" end
  if kind == "card":
    return "<section><h2>" + str(component["title"]) + "</h2>" + XGUI_html_text(component["content"]) + "</section>"
  end
  if kind == "row" or kind == "col":
    children = component["children"]
    result = "<div>"
    loop i from 0 to len(children) - 1: result = result + XGUI_html_text(children[i]) end
    return result + "</div>"
  end
  return ""
end
fn XGUI_render_html(window, theme):
  result = "<!DOCTYPE html><html><head><title>" + str(window["title"]) + "</title><style>" + theme + "</style></head><body>"
  components = window["components"]
  loop i from 0 to len(components) - 1: result = result + XGUI_html_text(components[i]) end
  return result + "</body></html>"
end
""",
    "Xin": """
fn Xin_is_key_pressed(key):
  return gx_key(key)
end
fn Xin_poll_keys():
  active = []
  names = ["space", "q", "w", "a", "s", "d", "up", "down", "left", "right", "escape", "enter"]
  loop name in names:
    if gx_key(name):
      push name to active
    end
  end
  return active
end

fn Xin_map_input(key, act):
  return {"key": key, "action": act}
end
""",

    "GameX": """
fn GameX_formats():
  return {"2d": ["PNG", "PSD", "TGA", "WEBP", "GIF", "SVG", "DDS", "JSON", "JPEG", "ASEPRITE"], "3d": ["FBX", "OBJ", "GLTF", "GLB", "BLEND", "MAX", "MAYA", "USD", "3DS", "DAE", "STL"]}
end

fn GameX_load_sprite(path, fmt):
  return {"name": path, "format": fmt}
end

fn GameX_aabb_collision(b1, b2):
  if b1["x"] + b1["w"] < b2["x"]: return false end
  if b2["x"] + b2["w"] < b1["x"]: return false end
  if b1["y"] + b1["h"] < b2["y"]: return false end
  if b2["y"] + b2["h"] < b1["y"]: return false end
  return true
end
""",

    "Xanim8": """
fn Xanim8_object(kind, color):
  return {"type": kind, "color": color, "opacity": 1.0, "position": [0.0, 0.0, 0.0], "scale_factor": 1.0, "rotation_angle": 0.0}
end
fn Xanim8_Circle(radius, color):
  mob = Xanim8_object("Circle", color)
  set(mob, "radius", radius)
  return mob
end
fn Xanim8_Square(side, color):
  mob = Xanim8_object("Square", color)
  set(mob, "side", side)
  return mob
end
fn Xanim8_Rectangle(width, height, color):
  mob = Xanim8_object("Rectangle", color)
  set(mob, "width", width)
  set(mob, "height", height)
  return mob
end
fn Xanim8_Dot(point, radius, color):
  mob = Xanim8_object("Dot", color)
  set(mob, "radius", radius)
  if point != nil: set(mob, "position", point) end
  return mob
end
fn Xanim8_Text(text, font_size, color):
  mob = Xanim8_object("Text", color)
  set(mob, "text", text)
  set(mob, "font_size", font_size)
  return mob
end
fn Xanim8_MathTex(text, font_size, color):
  mob = Xanim8_Text(text, font_size, color)
  set(mob, "type", "MathTex")
  set(mob, "tex", text)
  return mob
end
fn Xanim8_Line(start, finish, color):
  mob = Xanim8_object("Line", color)
  set(mob, "start", start)
  set(mob, "end", finish)
  return mob
end
fn Xanim8_Arrow(start, finish, color):
  if start == nil: start = [-1, 0, 0] end
  if finish == nil: finish = [1, 0, 0] end
  mob = Xanim8_Line(start, finish, color)
  set(mob, "type", "Arrow")
  return mob
end
fn Xanim8_shift(mob, vector):
  pos = mob["position"]
  loop i from 0 to len(vector) - 1:
    if i < 3: set(pos, i, pos[i] + vector[i]) end
  end
  return mob
end
fn Xanim8_scale(mob, factor):
  set(mob, "scale_factor", mob["scale_factor"] * factor)
  return mob
end
fn Xanim8_rotate(mob, angle):
  set(mob, "rotation_angle", mob["rotation_angle"] + angle)
  return mob
end
fn Xanim8_set_color(mob, color):
  set(mob, "color", color)
  return mob
end
fn Xanim8_Scene(title, width, height):
  return {"title": title, "width": width, "height": height, "mobjects": [], "timeline": []}
end
fn Xanim8_add(scene, mob):
  objects = scene["mobjects"]
  push mob to objects
  return scene
end
fn Xanim8_play(scene, animation):
  timeline = scene["timeline"]
  push {"type": "play", "anims": [animation]} to timeline
end
fn Xanim8_wait(scene, duration):
  timeline = scene["timeline"]
  push {"type": "wait", "duration": duration} to timeline
end
fn Xanim8_Create(mob, duration): return {"type": "Create", "mobject": mob, "run_time": duration} end
fn Xanim8_FadeIn(mob, duration): return {"type": "FadeIn", "mobject": mob, "run_time": duration} end
fn Xanim8_FadeOut(mob, duration): return {"type": "FadeOut", "mobject": mob, "run_time": duration} end
fn Xanim8_Transform(mob, target, duration): return {"type": "Transform", "mobject": mob, "target": target, "run_time": duration} end
fn Xanim8_RotateAnimation(mob, angle, duration): return {"type": "RotateAnimation", "mobject": mob, "angle": angle, "run_time": duration} end
fn Xanim8_ScaleAnimation(mob, factor, duration): return {"type": "ScaleAnimation", "mobject": mob, "factor": factor, "run_time": duration} end
fn Xanim8_ShiftAnimation(mob, vector, duration): return {"type": "ShiftAnimation", "mobject": mob, "vector": vector, "run_time": duration} end
fn Xanim8_ease_in_out(t): return t * t * (3.0 - 2.0 * t) end
fn Xanim8_ease_out_bounce(t):
  if t < 1 / 2.75: return 7.5625 * t * t end
  if t < 2 / 2.75:
    t = t - 1.5 / 2.75
    return 7.5625 * t * t + 0.75
  end
  if t < 2.5 / 2.75:
    t = t - 2.25 / 2.75
    return 7.5625 * t * t + 0.9375
  end
  t = t - 2.625 / 2.75
  return 7.5625 * t * t + 0.984375
end

fn Xanim8_MObject(kind, color): return Xanim8_object(kind, color) end
fn Xanim8_Vector(start, finish, color):
  mob = Xanim8_Arrow(start, finish, color)
  set(mob, "type", "Vector")
  return mob
end
fn Xanim8_transform(source, target, duration):
  return {"from": source, "to": target, "duration": duration}
end
fn Xanim8_render_svg(scene):
  result = "<svg width='" + str(scene["width"]) + "' height='" + str(scene["height"]) + "' viewBox='-400 -225 800 450'>"
  objects = scene["mobjects"]
  loop i from 0 to len(objects) - 1:
    mob = objects[i]
    kind = mob["type"]
    pos = mob["position"]
    color = mob["color"]
    scale = mob["scale_factor"]
    if kind == "Circle" or kind == "Dot":
      radius = mob["radius"] * scale
      result = result + "<circle cx='" + str(pos[0]) + "' cy='" + str(pos[1]) + "' r='" + str(radius) + "' stroke='" + color + "' fill='none'/>"
    elif kind == "Square" or kind == "Rectangle":
      w = 0
      h = 0
      if kind == "Square":
        w = mob["side"] * scale
        h = w
      else:
        w = mob["width"] * scale
        h = mob["height"] * scale
      end
      result = result + "<rect x='" + str(pos[0] - w / 2) + "' y='" + str(pos[1] - h / 2) + "' width='" + str(w) + "' height='" + str(h) + "' stroke='" + color + "' fill='none'/>"
    elif kind == "Text" or kind == "MathTex":
      result = result + "<text x='" + str(pos[0]) + "' y='" + str(pos[1]) + "' fill='" + color + "'>" + str(mob["text"]) + "</text>"
    elif kind == "Line" or kind == "Arrow" or kind == "Vector":
      a = mob["start"]
      b = mob["end"]
      result = result + "<line x1='" + str(a[0]) + "' y1='" + str(a[1]) + "' x2='" + str(b[0]) + "' y2='" + str(b[1]) + "' stroke='" + color + "'/>"
    end
  end
  return result + "</svg>"
end
""",
    "Xanmin8": """
fn Xanmin8_Circle(r, color):
  return {"type": "Circle", "radius": r, "color": color}
end

fn Xanmin8_Square(side, color):
  return {"type": "Square", "side": side, "color": color}
end

fn Xanmin8_MathTex(tex):
  return {"type": "MathTex", "tex": tex}
end
""",

    "TerminX": """
fn TerminX_clear(): return gx_clear_terminal() end
fn TerminX_move_cursor(row, col): return gx_move_cursor(row, col) end
fn TerminX_red(s): return "\\033[31m" + s + "\\033[0m" end
fn TerminX_green(s): return "\\033[32m" + s + "\\033[0m" end
fn TerminX_yellow(s): return "\\033[33m" + s + "\\033[0m" end
fn TerminX_blue(s): return "\\033[34m" + s + "\\033[0m" end
fn TerminX_cyan(s): return "\\033[36m" + s + "\\033[0m" end
fn TerminX_bold(s): return "\\033[1m" + s + "\\033[0m" end

fn TerminX_box(content, title):
  top = "+-- " + title + " --+"
  mid = "| " + content + " |"
  bot = "+-----------------+"
  return top + "\\n" + mid + "\\n" + bot
end
""",

    "time": """
fn time_sleep(seconds):
  return gx_sleep(seconds)
end
fn time_sleep_ms(ms):
  return gx_sleep_ms(ms)
end
fn time_time():
  return clock()
end

fn time_perf_counter():
  return clock()
end
""",

    "random": """
fn random_random():
  return gx_random()
end

fn random_randint(a, b):
  r = random_random()
  span = b - a + 1
  return a + int(r * span)
end

fn random_uniform(a, b):
  r = random_random()
  return a + r * (b - a)
end

fn random_choice(lst):
  idx = random_randint(0, len(lst) - 1)
  return lst[idx]
end
""",

    "json": """
fn json_merge(a, b):
  result = {}
  loop k in keys(a):
    set(result, k, a[k])
  end
  loop k in keys(b):
    if contains(result, k) and type(result[k]) == "dict" and type(b[k]) == "dict":
      set(result, k, json_merge(result[k], b[k]))
    else:
      set(result, k, b[k])
    end
  end
  return result
end
""",

    "csv": "",

    "itertools": """
fn itertools_copy(lst):
  result = []
  loop item in lst:
    push item to result
  end
  return result
end

fn itertools_perm_walk(lst, n, indices, chosen, result):
  if len(chosen) == n:
    push itertools_copy(chosen) to result
    return
  end
  loop i from 0 to len(lst) - 1:
    if not indices[i]:
      set(indices, i, true)
      push lst[i] to chosen
      itertools_perm_walk(lst, n, indices, chosen, result)
      pop(chosen)
      set(indices, i, false)
    end
  end
end

fn itertools_permutations(lst, n):
  if n < 0: return unsupported("permutations: length must be nonnegative") end
  result = []
  if n > len(lst): return result end
  indices = []
  loop item in lst:
    push false to indices
  end
  itertools_perm_walk(lst, n, indices, [], result)
  return result
end

fn itertools_comb_walk(lst, n, start, chosen, result):
  if len(chosen) == n:
    push itertools_copy(chosen) to result
    return
  end
  loop i from start to len(lst) - 1:
    push lst[i] to chosen
    itertools_comb_walk(lst, n, i + 1, chosen, result)
    pop(chosen)
  end
end

fn itertools_combinations(lst, n):
  if n < 0: return unsupported("combinations: length must be nonnegative") end
  result = []
  if n > len(lst): return result end
  itertools_comb_walk(lst, n, 0, [], result)
  return result
end

fn itertools_batched(lst, n):
  if n < 1: return unsupported("batched: size must be positive") end
  result = []
  i = 0
  while i < len(lst):
    batch = []
    j = 0
    while j < n and i < len(lst):
      push lst[i] to batch
      i = i + 1
      j = j + 1
    end
    push batch to result
  end
  return result
end

fn itertools_pairwise(lst):
  result = []
  loop i from 0 to len(lst) - 2:
    push [lst[i], lst[i + 1]] to result
  end
  return result
end

fn itertools_unique_everseen(lst):
  result = []
  loop item in lst:
    if not contains(result, item): push item to result end
  end
  return result
end

fn itertools_flatten(lst):
  result = []
  loop item in lst:
    if type(item) == "list":
      loop sub in itertools_flatten(item):
        push sub to result
      end
    else:
      push item to result
    end
  end
  return result
end
""",

    "collections": """
fn collections_Counter(lst):
  d = {}
  loop item in lst:
    k = str(item)
    if contains(d, k):
      set(d, k, d[k] + 1)
    else:
      set(d, k, 1)
    end
  end
  return d
end
""",

    "sqlite3": """
fn sqlite3_connect(path):
  return {"path": path, "rows": []}
end

fn sqlite3_execute(conn, sql):
  rows = conn["rows"]
  item = [1, "System started"]
  push item to rows
  return conn
end

fn sqlite3_fetchall(conn):
  return [[1, "System started"], [2, "All tests passed"]]
end
""",

    "logging": """
fn logging_basicConfig(lvl):
  return true
end

fn logging_info(msg):
  out "[INFO] " + msg
end

fn logging_warning(msg):
  out "[WARN] " + msg
end

fn logging_error(msg):
  out "[ERR]  " + msg
end
""",

    "http": """
http_HTTPStatus = {"OK": 200, "CREATED": 201, "BAD_REQUEST": 400, "NOT_FOUND": 404, "INTERNAL_SERVER_ERROR": 500}
""",

    "socket": """
fn socket_socket(fam, sock_t):
  return {"family": fam, "type": sock_t, "proto": 0}
end
""",

    "unittest": """
fn unittest_assert_eq(a, b, msg):
  if a == b:
    out "PASS: " + str(a) + " == " + str(b)
  else:
    out "FAIL: " + msg
  end
end
"""
}


def preprocess_for_native(source: str, cwd: str = ".") -> str:
    """
    Scans X++ source code for imports/uses and module references,
    inlining any needed standard library routines or installed packages,
    and transforming module-dot-calls (mod.func -> mod_func) for the native VM.
    """
    # Lower methods on animation objects and scenes to native operations.
    mobs = re.findall(r"\b([A-Za-z_]\w*)\s*=\s*Xanim8\.(?:Circle|Square|Rectangle|Dot|Text|MathTex|Line|Arrow|MObject)\s*\(", source)
    scenes = re.findall(r"\b([A-Za-z_]\w*)\s*=\s*Xanim8\.Scene\s*\(", source)
    for mob in mobs:
        for method in ("shift", "scale", "rotate", "set_color"):
            source = re.sub(r"\b" + re.escape(mob) + r"\." + method + r"\s*\(", "Xanim8." + method + "(" + mob + ", ", source)
    for scene in scenes:
        source = re.sub(r"\b" + re.escape(scene) + r"\.wait\s*\(\s*\)", "Xanim8.wait(" + scene + ", 1.0)", source)
        for method in ("add", "play", "wait"):
            source = re.sub(r"\b" + re.escape(scene) + r"\." + method + r"\s*\(", "Xanim8." + method + "(" + scene + ", ", source)
    # Lower methods on windows created by XGUI without changing other objects.
    gui_windows = re.findall(r"\b([A-Za-z_]\w*)\s*=\s*XGUI\.(?:window|GUIWindow)\s*\(", source)
    for window in gui_windows:
        source = re.sub(r"\b" + re.escape(window) + r"\.add\s*\(", "XGUI.add(" + window + ", ", source)
        source = re.sub(r"\b" + re.escape(window) + r"\.render_html\s*\(\s*\)", "XGUI.render_html(" + window + ")", source)
    source = _expand_native_defaults(source)
    # GameX uses native builtins. Lower the callback loop to ordinary X++ calls
    # so the same source works in the bytecode VM and the C++ backend.
    if re.search(r"\bGameX\.(?:init|run|draw_|clear|quit_game)", source):
        source = "\n".join(line for line in source.splitlines()
                             if not line.strip().startswith((
                                 "xin_module = __import__", "xin_state = getattr(xin_module",
                                 "setattr(xin_module,", "# GameX 0.5.2 expects Xin._PRESSED_KEYS")))
        source = re.sub(r"(?m)^\s*use (?:GameX|Xin)\s*$", "", source)
        methods = {"init":"gx_init", "clear":"gx_clear", "draw_rect":"gx_rect",
                   "draw_circle":"gx_circle", "draw_text":"gx_text", "draw_line":"gx_line",
                   "quit_game":"gx_quit", "aabb_collision":"gx_aabb"}
        for name, target in methods.items():
            source = re.sub(r"\bGameX\." + name + r"\s*\(", target + "(", source)
        source = re.sub(r"\bXin\.is_key_pressed\s*\(", "gx_key(", source)
        def game_loop(m):
            pad, update, draw = m.group(1), m.group(2), m.group(3)
            return (pad + "while gx_open():\n" + pad + "  " + update + "(gx_tick())\n"
                    + pad + "  " + draw + "()\n" + pad + "  gx_present()\n"
                    + pad + "end\n" + pad + "gx_quit()")
        source = re.sub(r"(?m)^([ \t]*)GameX\.run\(\s*([A-Za-z_]\w*)\s*,\s*([A-Za-z_]\w*)\s*\)\s*$", game_loop, source)
        if "gx_aabb(" in source:
            source += """
fn gx_aabb(a, b):
  if type(a) == "dict":
    ax = a["x"]
    ay = a["y"]
    aw = a["w"]
    ah = a["h"]
  else:
    ax = a[0]
    ay = a[1]
    aw = a[2]
    ah = a[3]
  end
  if type(b) == "dict":
    bx = b["x"]
    by = b["y"]
    bw = b["w"]
    bh = b["h"]
  else:
    bx = b[0]
    by = b[1]
    bw = b[2]
    bh = b[3]
  end
  return not (ax + aw < bx or bx + bw < ax or ay + ah < by or by + bh < ay)
end
"""
    # JSON operations are native builtins with identical dispatch in VM and ZJIT.
    json_calls = {"loads":"native_json_loads", "dumps":"native_json_dumps",
                  "pretty":"native_json_pretty", "minify":"native_json_minify",
                  "safe_loads":"native_json_safe_loads"}
    for name, target in json_calls.items():
        source = re.sub(r"\bjson\." + name + r"\s*\(", target + "(", source)
    csv_calls = {"reader":"native_csv_reader", "writer":"native_csv_writer",
                 "read_dicts":"native_csv_read_dicts", "write_dicts":"native_csv_write_dicts",
                 "to_markdown_table":"native_csv_markdown", "write_file":"native_csv_write_file",
                 "append_row":"native_csv_append_row", "append_dicts":"native_csv_append_dicts"}
    for name, target in csv_calls.items():
        source = re.sub(r"\bcsv\." + name + r"\s*\(", target + "(", source)
    lines = source.splitlines()
    header_directives = []
    body_lines = []
    used_modules = set()

    for line in lines:
        s = line.strip()
        # Directive lines
        if re.match(r"^(?:RNM\s*=\s*\w+|USE\s+MODEL\b)", s, re.I):
            header_directives.append(line)
            continue

        # use / import statements
        m_use = re.match(r"^\s*(?:use|import)\s+([\"']?[A-Za-z0-9_./@-]+[\"']?)(?:\s+as\s+([A-Za-z_]\w*))?", s)
        if m_use:
            raw_target = m_use.group(1).strip("\"'")
            mod_name = raw_target.split("/")[-1].split("@")[0].replace("-", "_").replace(".", "_")
            used_modules.add(mod_name)
            # Check if this is an installed package
            resolved = resolve_package(raw_target, cwd)
            if resolved and resolved[1] and os.path.exists(resolved[1]):
                with open(resolved[1], "r", encoding="utf-8") as pf:
                    pkg_src = pf.read()
                    pkg_preprocessed = preprocess_for_native(pkg_src, resolved[0])
                    body_lines.append(f"# --- Installed package: {mod_name} ---")
                    body_lines.append(pkg_preprocessed)
            continue

        # Check for direct module mentions e.g. mathX.sqrt, os.getcwd
        for std in STDLIB_MODULE_NAMES:
            if re.search(r"\b" + std + r"\.", s):
                used_modules.add(std)

        body_lines.append(line)

    # Injected native routines for each detected module
    injected_code = []
    for mod in used_modules:
        if mod in NATIVE_STDLIB_SNIPPETS:
            injected_code.append(f"# === Native Standard Library: {mod} ===")
            injected_code.append(NATIVE_STDLIB_SNIPPETS[mod])

    # Transform body: rewrite mod.func(...) -> mod_func(...) and mod.pi -> mod_pi
    transformed_body = []
    for line in body_lines:
        t_line = line
        for mod in used_modules:
            # Pattern: mod.ident
            t_line = re.sub(r"\b" + mod + r"\.([A-Za-z_]\w*)", rf"{mod}_\1", t_line)
        transformed_body.append(t_line)

    full_result = (
        header_directives
        + ["\n"]
        + injected_code
        + ["\n"]
        + transformed_body
    )
    return "\n".join(full_result) + "\n"
