![X++ logo](icons/xpp-logo.png)

# X++ (XPlusPlus) v0.5.0
*Programming For Everyone*

**X++ v0.5.0: The Standard Library Overhaul & Clean Update Release**
**Same pseudocode. Same ease. 35 Supercharged Standard Libraries + Clean Update Installer + Upgraded Emblem + Native VM + XPM + Xite IDE.**

X++ is an intent-driven language: you write **strict pseudocode** (or loose English steps for the AI mode), type one command, and it *booms*. Version 0.5.0 delivers a ground-up upgrade of all **35 standard libraries** (mathematics, symbolic CAS, calculus, scientific computing, plotting, web scraping, web apps, 2D/3D game engine, animation, terminal UI, GUI, networking, SQLite, data structures, and system utilities), a **clean update system** in the installer (`--update`), and an **upgraded v0.5.0 neon-glass brand emblem**.

ALL standard libraries work seamlessly across all RNMs: `XCOM`, `XITR`, `ZCOM`, `ZITR`, `ZJIT`.

---

## Quick Start

```bash
# Run any X++ program
x run app.xp

# Launch Xite IDE v0.5.0
xite
# or
python3 xite.py

# Clean Update (removes old xpp folders & lets you choose which .xp files to keep)
./setup.sh --update        # Linux / macOS
setup.bat --update         # Windows

# Install a package from GitHub
x install github.com/<owner>/<repo>

# List installed packages
x list
```

---

## Clean Update System (v0.5.0)
The universal setup engine (`setup.sh`, `setup.bat`, `tools/xpp_setup.py`, `tools/xpp_setup_gui.py`) now includes a built-in **Update Mode**:
- **Automatic Cleanup**: Finds and removes old folders with `xpp` in their name before installing the new version.
- **Selective `.xp` Preservation**: Scans for `.xp` files and lets you interactively choose which `.xp` files to **keep** (or `--keep-all` / `--keep <pattern>` in CLI, or via the checklist dialog in the GUI installer).
- **One-Shot Setup**: Installs Python package & CLI shims (`x`, `xpp`, `xite`), builds/installs `xppvm`, registers VS Code extension + `.xp` file icons, and verifies the installation.

---

## Execution Modes (RNMs)

| RNM | Name | What it is | Needs |
|-----|------|------------|-------|
| `RNM=ZITR` | Native fast VM (default) | Stack VM over `.xbc` bytecode with NaN boxing | `xppvm` |
| `RNM=ZCOM` | Strict bytecode AOT | `.xp` -> `.xbc` bytecode, verifiable/disassemblable | `xppvm` |
| `RNM=ZJIT` | Native AOT backend | `.xp` -> C++ -> machine code (with portable fallback) | `xppvm` |
| `RNM=XCOM` | Strict AOT (Python bytecode) | `.xp` -> Python bytecode | Python 3.9+ |
| `RNM=XITR` | Fast VM (Python exec) | Fast code-object cache | Python 3.9+ |
| `RNM=ITR`  | AI intent compiler | LLM translates English steps -> executable | OpenRouter key |

---

## Package Management System (XPM)

```bash
# Install library from GitHub
x install github.com/user/libname
x install user/libname

# Install project dependencies from xpp.json
x install

# Remove, list, or update libraries
x remove libname
x list
x update [libname]

# Initialize a new project
x init my_project
```

---

## Standard Libraries (35 Upgraded Modules)

### Mathematical & Scientific Libs
- **`mathX`**: 100+ math, trig, hyperbolic, combinatorics, activation (`relu`, `gelu`, `swish`, `mish`, `softmax`), number theory (`sieve`, `totient`, `mod_inv`), and statistical functions.
- **`Xnum`**: N-dimensional arrays (`NDArray`), `zeros`, `ones`, `eye`, `linspace`, `logspace`, `matmul`, `dot`, `outer`, `tril`, `triu`, `histogram`, `percentile`, `where`.
- **`Xlin`**: Linear algebra: `det`, `inv`, `pinv`, `solve`, `least_squares`, `lu`, `qr`, `cholesky`, `svd`, `eig`, `gram_schmidt`, `expm`, `condition_number`.
- **`Xsci`**: Optimization (`minimize`, `minimize_nelder_mead`), `root`, `bisection`, `secant`, `curve_fit`, `poly_fit`, `linregress`, `quad`, `simpson`, `fft`/`ifft`, `rk4`, `kmeans`, probability distributions.
- **`XCAS`**: Symbolic algebra: `var`, `const`, `diff`, `diff_n`, `integrate`, `expand`, `factor`, `simplify`, `solve`, `taylor_series`, `maclaurin`, `poly_roots`, `to_latex`.
- **`XCalculus`**: `limit`, `derivative`, `partial_derivative`, `gradient`, `jacobian`, `hessian`, `divergence`, `curl`, `laplacian`, `romberg`, `gauss_legendre`, `double_integral`, `triple_integral`, `ode_rk4_system`, `pde_heat_1d`.
- **`Xplotlib`**: 2D/3D/4D plotting (`plot`, `scatter`, `bar`, `hist`, `pie`, `box_plot`, `heatmap`, `candlestick`, `radar_chart`, `polar_plot`, `surface3d`, `animate`) with ASCII, SVG, and HTML export.

### Web, Scraping & GUI Libs
- **`ScrapeX`**: DOM parser, CSS selectors (`select`, `select_one`), `Session`, `extract_tables`, `extract_links`, `extract_images`, `extract_meta_tags`, `extract_opengraph`, `extract_json_ld`, `extract_rss`, `to_markdown`.
- **`XWeb`**: Full HTML5 component DSL, `Router`, `WebApp`, `dashboard`, `markdown_to_html`, `sanitize_html`, `json_response`, `sse_event`.
- **`XWview`**: Desktop WebView shell (`create_window`, `load_html`, `load_url`, `inject_js`, `bind_function`, `glass_shell`).
- **`GraphiX`**: 2D/SVG vector canvas (`rect`, `rounded_rect`, `circle`, `ellipse`, `star`, `bezier_curve`, `linear_gradient`, `radial_gradient`, `save_svg`, `save_html`).
- **`XGUI`**: Modern themed UI builder (`window`, `card`, `button`, `text_input`, `slider`, `switch`, `tabs`, `accordion`, `data_table`, `toast`, `THEMES`).

### Terminal, Input, Game & Animation Libs
- **`TerminX`**: ANSI colors, `box`, `panel`, `table`, `tree`, `progress_bar`, `sparkline`, `bar_chart`, `spinner`, `banner`.
- **`Xin`**: Keyboard/mouse input, `HotkeyManager`, `MacroRecorder`, `wait_for_key`, `map_input`.
- **`GameX`**: 2D/3D game engine (`Sprite2D`, `Model3D`, `Camera2D`, `PhysicsBody`, `StateMachine`, `astar_grid`, `raycast_box`, `particle_emitter`, AABB/circle collisions).
- **`Xanmin8`**: Manim-style math animation engine (`Scene`, `MObject`, `Circle`, `Square`, `Arrow`, `Axes`, `MathTex`, `Create`, `FadeIn`, `FadeOut`, `Transform`, `render_svg`).

### System, Data & Network Libs
- **`os`**, **`sys`**, **`pathlib`**, **`shutil`**, **`time`** (`Stopwatch`, `measure`), **`datetime`** (`DateTime`, `parse`, `date_range`, `humanize`), **`random`** (`uuid4`, `token_hex`, `gauss`, `weighted_choice`), **`json`** (`query`, `set_path`, `merge`, `flatten`, `diff`), **`csv`** (`DictReader`, `DictWriter`, `to_markdown`, `to_json`), **`re`** (`finditer`, `named_groups`, `extract_emails`, `slugify`), **`collections`** (`LRUCache`, `PriorityQueue`, `Trie`, `Graph`), **`itertools`** (`chunk`, `window`, `deep_flatten`, `pairwise`, `partition`), **`functools`** (`pipe`, `compose`, `memoize`, `once`, `retry`), **`urllib`**, **`http`** (`Session`, `get`, `post`, `put`, `patch`, `delete`), **`socket`**, **`unittest`** (`TestCase`, `MockFn`, `benchmark`), **`logging`** (`Logger`, JSON mode, file output), **`sqlite3`** (`Connection`, `create_table`, `insert`, `select`, `to_json`, `to_csv`).

---

## License
GPL-3.0 — Author: **Aagastya Verma** (`aagastyaverma6-sys`) • Site: https://xpplang.vercel.app
