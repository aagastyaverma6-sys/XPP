# X++ v0.4.8 Release Notes – The Developer Studio & Core Expansion Release

**Release Date:** 06 Nov 2026 • **Tag:** `v0.4.8` • **Previous:** `v0.4.7`

X++ v0.4.8 is the **Developer Studio & Core Expansion Release**, introducing an end-to-end overhaul of the native **Xite IDE** with a built-in interactive terminal, a refined transparent brand identity, deep standard library expansions across machine learning, numerical calculus, and terminal UI, and zero-defect execution reliability across all runtime engines.

---

## What's New in v0.4.8

### 1. Complete Xite IDE Studio Overhaul (`xite.py`)
- **Cupertino Glassmorphism Interface**: Sleek dark aesthetic (`#0d0f18`, `#131524`, `#151726`) with electric indigo (`#818cf8`), neon violet (`#c084fc`), and sky cyan (`#38bdf8`) accents.
- **Multi-Tab Workspace**: Tabbed buffer management with unsaved status indicators (`•`), path breadcrumbs, close buttons, and tab switching.
- **Built-in Fully Functional Terminal (VS Code-grade)**:
  - True interactive PTY (pseudo-terminal) shell on Unix/macOS with piped fallback on Windows.
  - Live 16/256 ANSI escape color rendering (`\033[...m`), bold, dim, and underline styles.
  - Keystroke piping, `\r` carriage return live progress updates, and command history (Up/Down arrow recall).
  - Quick action toolbar: Terminal tabs, kill/restart (`🗑`), clear (`🧹`), and direct execution.
- **Context-Aware IntelliSense & Autocomplete**:
  - Floating completion popup triggered automatically on typing or via `Ctrl+Space`.
  - Live autocompletion for all X++ keywords, built-ins, standard library namespaces (`mathX`, `Xnum`, `Xlin`, etc.), namespace methods (e.g. `mathX.` or `Xnum.`), and user-defined functions parsed dynamically from the buffer.
- **Activity Bar & Collapsible Side Panels (`Ctrl+B`)**:
  - **Explorer**: Hierarchical project tree with dedicated file icons (`⚡ .xp`, `📁 folder`, `📄 file`).
  - **Global Workspace Search**: Full-text regex search across all project files with jump-to-match navigation.
  - **Source Control (Git)**: Live branch display (` branch`), staged/unstaged file list, and status refresh.
  - **XPM Package Manager GUI**: Direct package installation with `@tag` or `#branch` pinning.
- **Integrated Tooling**:
  - Single-click Code Formatter (`x fmt`).
  - Linter & Syntax Checker (`x check`) with Rust/Clang-grade diagnostic pointers linked to the **Problems** tab.
  - Test Suite Discovery & Runner (`x test`).
  - Active RNM engine selector (`ZITR`, `ZCOM`, `ZJIT`, `XITR`, `XCOM`, `ITR`, `AI`).
  - Command Palette (`Ctrl+Shift+P` / `F1`).

---

### 2. Minimalist Transparent Brand Identity
- **Vector Loop Emblem (`icons/xpp-logo-minimal.svg`)**:
  - Continuous monoline vector loop emblem with transparent background (zero boxed background or clipping masks).
  - Luminous gradient contour contouring from electric cyan (`#38bdf8`) to vibrant indigo (`#818cf8`), neon violet (`#c084fc`), and vivid magenta (`#f472b6`).
  - Luminous bloom glow filter with vibrant accent plus glyphs.
- **Multi-Resolution Asset Suite**:
  - Full range of transparent PNGs: `16x16`, `24x24`, `32x32`, `48x48`, `64x64`, `128x128`, `256x256`, `512x512`, `1024x1024`, and VS Code extension icons.
  - Multi-resolution Windows icon (`icons/xpp.ico`) with 32-bit RGBA transparency across all sizes.

---

### 3. Standard Library Core Expansions
Dozens of high-impact functions added across the 34 standard library suites:

- **`mathX`**:
  - Number Theory: `prime_factors(n)`, `next_prime(n)`, `is_power_of_two(n)`, `mod_pow(b, e, m)`, `mod_inv(a, m)`, `fib(n)`
  - Machine Learning & Activation: `sigmoid(x)`, `relu(x)`, `leaky_relu(x)`, `softmax(lst)`
  - Statistics & Distances: `percentile(lst, p)`, `iqr(lst)`, `covariance(x, y)`, `correlation(x, y)`, `zscore(lst)`, `dist_euclidean(p1, p2)`, `dist_manhattan(p1, p2)`, `norm(vec, p)`
  - Math Helpers: `sign(x)`, `frac(x)`, `smoothstep(edge0, edge1, x)`
- **`Xnum`**:
  - `cumsum(arr)`, `diff(arr, n)`, `argmax(arr)`, `argmin(arr)`, `sort(arr)`, `argsort(arr)`, `unique(arr)`, `diag(v)`
  - `outer(u, v)`, `concatenate(arrays)`, `stack(arrays)`, `logspace(start, stop, num)`, `repeat(arr, n)`, `where(cond, x, y)`, `nonzero(arr)`, `all_close(a, b)`
- **`Xlin`**:
  - `cholesky(A)`: Cholesky decomposition $A = L L^T$ for symmetric positive-definite matrices
  - `rank(A)`: Matrix rank via row reduction
  - `matrix_power(A, p)`: Matrix exponentiation
  - `outer(u, v)`, `gram_schmidt(vectors)`, `frobenius_norm(A)`, `condition_number(A)`, `least_squares(A, b)`, `identity(n)`
- **`Xsci`**:
  - Root Finding: `bisection(fn, a, b)`, `secant(fn, x0, x1)`
  - Differential Equations: `rk4(f, y0, t_span, h)` (4th-order Runge-Kutta ODE numerical integrator / `integrate_ode`)
  - Signal & Data: `moving_average(data, window)`, `standardize(data)`, `minmax_scale(data)`, `exponential_pdf(x, scale)`, `chi2_pdf(x, k)`
- **`ScrapeX`**:
  - `extract_meta_tags(dom)`, `extract_headings(dom)`, `extract_forms(dom)`
  - `strip_tags(html)`, `clean_text(html)`, `extract_emails(text)`, `extract_urls(text)`
- **`TerminX`**:
  - `banner(text, subtitle, width, color)`, `hr(char, width, color)`, `spinner(label, frames)`, `key_value(pairs)`, `badge(text, bg, fg)`
- **`GameX`**:
  - `point_in_rect(px, py, rx, ry, rw, rh)`, `distance(x1, y1, x2, y2)`, `clamp_vector(vx, vy, max_len)`
  - `raycast_box(...)`: 2D AABB raycast intersection
  - `smooth_damp(...)`: Unity-style critically damped spring interpolation
  - `screen_wrap(x, y, w, h)`: Toroidal coordinate wrapping

---

### 4. Zero-Defect Execution Reliability
- Fixed `ZJIT` runtime fall-through when native compilers are absent, seamlessly executing on Python-backed engines.
- Extended regression test suite in `bench/test_v045.py` to 100 automated assertions with 100% pass rate.
- Verified test discovery (`x test`), syntax linting (`x check`), and canonical formatting (`x fmt`).

---

## Upgrading

```bash
# Pull latest changes
git pull origin main

# Verify version
x version
```

**Full diff:** `v0.4.7...v0.4.8` • **License:** GPL-3.0 • **Author:** Aagastya Verma / Atom Software • **Site:** https://xpplang.vercel.app
