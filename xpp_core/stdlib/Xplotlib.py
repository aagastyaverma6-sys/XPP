"""
Xplotlib - Plotting & Graph Visualization for X++ (Matplotlib counterpart)
Outputs 2D, 3D, and 4D (animated) plots in interactive GUI windows,
SVG files, HTML Canvas, or high-resolution terminal ASCII fallback.
"""

import math
import os
import sys
import tempfile
from . import XModule
from ._win_runtime import register_window, mark_shown

try:
    import matplotlib as _matplotlib
    import matplotlib.pyplot as _plt
    from matplotlib import animation as _mpl_anim
except Exception:
    _matplotlib = None
    _plt = None
    _mpl_anim = None

class Figure:
    def __init__(self):
        self.plots = []
        self.plot_title = ""
        self.xlabel_str = ""
        self.ylabel_str = ""
        self.zlabel_str = ""
        self.show_grid = True
        self.is_3d = False
        self.is_animated = False
        self.frames = []
        self.interval = 50

    def show(self, blocking=True):
        return show(self, blocking=blocking)

_CURRENT_FIG = Figure()

def figure():
    global _CURRENT_FIG
    _CURRENT_FIG = Figure()
    return _CURRENT_FIG

def plot(x, y=None, label="", color="#3b82f6", linestyle="-", marker=""):
    global _CURRENT_FIG
    if y is None:
        y = x
        x = list(range(len(y)))
    _CURRENT_FIG.plots.append({
        "type": "line", "x": list(x), "y": list(y),
        "label": label, "color": color, "linestyle": linestyle, "marker": marker
    })
    register_window(_CURRENT_FIG)

def scatter(x, y, s=20, c="#ef4444", label=""):
    global _CURRENT_FIG
    _CURRENT_FIG.plots.append({
        "type": "scatter", "x": list(x), "y": list(y),
        "size": s, "color": c, "label": label
    })
    register_window(_CURRENT_FIG)

def bar(x, height, width=0.8, color="#10b981", label=""):
    global _CURRENT_FIG
    _CURRENT_FIG.plots.append({
        "type": "bar", "x": list(x), "y": list(height),
        "width": width, "color": color, "label": label
    })
    register_window(_CURRENT_FIG)

def hist(data, bins=10, color="#8b5cf6"):
    global _CURRENT_FIG
    min_v, max_v = min(data), max(data)
    bin_w = (max_v - min_v) / bins if max_v > min_v else 1.0
    counts = [0] * bins
    for v in data:
        idx = min(int((v - min_v) / bin_w), bins - 1)
        counts[idx] += 1
    centers = [min_v + (i + 0.5) * bin_w for i in range(bins)]
    bar(centers, counts, width=bin_w * 0.9, color=color)

def _iso_project(xs, ys, zs):
    px, py = [], []
    for xi, yi, zi in zip(xs, ys, zs):
        x_f, y_f, z_f = float(xi), float(yi), float(zi)
        px.append(x_f - y_f * 0.65)
        py.append(z_f + (x_f + y_f) * 0.35)
    return px, py

def plot3d(x, y, z, color="#06b6d4"):
    global _CURRENT_FIG
    _CURRENT_FIG.is_3d = True
    px, py = _iso_project(x, y, z)
    _CURRENT_FIG.plots.append({
        "type": "line3d", "x": px, "y": py, "x3": list(x), "y3": list(y), "z": list(z), "color": color
    })
    register_window(_CURRENT_FIG)

def scatter3d(x, y, z, s=20, c="#f59e0b"):
    global _CURRENT_FIG
    _CURRENT_FIG.is_3d = True
    px, py = _iso_project(x, y, z)
    _CURRENT_FIG.plots.append({
        "type": "scatter3d", "x": px, "y": py, "x3": list(x), "y3": list(y), "z": list(z), "size": s, "color": c
    })
    register_window(_CURRENT_FIG)

def surface3d(X, Y, Z, cmap="viridis"):
    global _CURRENT_FIG
    _CURRENT_FIG.is_3d = True
    rows = len(Z)
    cols = len(Z[0]) if rows > 0 else 0
    for r in range(rows):
        xr = X[r] if isinstance(X[0], (list, tuple)) else X
        yr = Y[r] if isinstance(Y[0], (list, tuple)) else [Y[r]] * cols
        px, py = _iso_project(xr, yr, Z[r])
        _CURRENT_FIG.plots.append({"type": "line3d", "x": px, "y": py, "color": "#38bdf8"})
    for c in range(cols):
        xc = [X[r][c] for r in range(rows)] if isinstance(X[0], (list, tuple)) else [X[c]] * rows
        yc = [Y[r][c] for r in range(rows)] if isinstance(Y[0], (list, tuple)) else Y
        zc = [Z[r][c] for r in range(rows)]
        px, py = _iso_project(xc, yc, zc)
        _CURRENT_FIG.plots.append({"type": "line3d", "x": px, "y": py, "color": "#818cf8"})
    register_window(_CURRENT_FIG)

def animate(frame_generator, total_frames=60, interval=50):
    global _CURRENT_FIG
    _CURRENT_FIG.is_animated = True
    _CURRENT_FIG.interval = interval
    _CURRENT_FIG.frames = []
    for i in range(total_frames):
        fig = Figure()
        frame_generator(i, fig)
        _CURRENT_FIG.frames.append(fig)

def title(t):
    _CURRENT_FIG.plot_title = t

def xlabel(l):
    _CURRENT_FIG.xlabel_str = l

def ylabel(l):
    _CURRENT_FIG.ylabel_str = l

def zlabel(l):
    _CURRENT_FIG.zlabel_str = l

def grid(b=True):
    _CURRENT_FIG.show_grid = b


def render_ascii(fig=None, width=60, height=20):
    """Renders high-quality terminal ASCII plot."""
    if isinstance(fig, (list, tuple)):
        f = Figure()
        f.plots.append({"type": "line", "x": list(range(len(fig))), "y": list(fig), "label": "", "color": "#3b82f6", "linestyle": "-", "marker": ""})
    else:
        f = fig or _CURRENT_FIG
    if not f.plots:
        return "[Empty Plot]"

    all_x = []
    all_y = []
    for p in f.plots:
        if "x" in p and "y" in p:
            all_x.extend(p["x"])
            all_y.extend(p["y"])

    if not all_x or not all_y:
        return "[3D Plot]"

    min_x, max_x = min(all_x), max(all_x)
    min_y, max_y = min(all_y), max(all_y)
    if max_x == min_x: max_x += 1.0
    if max_y == min_y: max_y += 1.0

    canvas = [[" " for _ in range(width)] for _ in range(height)]

    for p in f.plots:
        char = "*" if p["type"] == "scatter" else ("|" if p["type"] == "bar" else "+")
        for x_val, y_val in zip(p.get("x", []), p.get("y", [])):
            col = int((x_val - min_x) / (max_x - min_x) * (width - 1))
            row = int((max_y - y_val) / (max_y - min_y) * (height - 1))
            col = max(0, min(width - 1, col))
            row = max(0, min(height - 1, row))
            canvas[row][col] = char

    lines = []
    if f.plot_title:
        lines.append(f"  {f.plot_title.center(width)}")
    for r in range(height):
        y_val = max_y - r * (max_y - min_y) / (height - 1)
        lines.append(f"{y_val:8.2f} |" + "".join(canvas[r]))
    lines.append(" " * 9 + "+" + "-" * width)
    lines.append(f"          {min_x:<10.2f}{' ' * (width - 24)}{max_x:>10.2f}")
    if f.xlabel_str:
        lines.append(f"          {f.xlabel_str.center(width)}")
    return "\n".join(lines)


def render_svg(fig=None, width=640, height=400):
    """Generates standalone scalable SVG graphic."""
    f = fig or _CURRENT_FIG
    all_x, all_y = [], []
    for p in f.plots:
        all_x.extend(p.get("x", []))
        all_y.extend(p.get("y", []))
    min_x = min(all_x) if all_x else 0
    max_x = max(all_x) if all_x else 1
    min_y = min(all_y) if all_y else 0
    max_y = max(all_y) if all_y else 1
    if min_x == max_x: max_x += 1
    if min_y == max_y: max_y += 1

    svg = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" style="background:#1e1e2e; font-family:sans-serif;">']
    # Title
    if f.plot_title:
        svg.append(f'<text x="{width/2}" y="30" fill="#cdd6f4" font-size="16" text-anchor="middle" font-weight="bold">{f.plot_title}</text>')

    # Axis box
    pad = 50
    svg.append(f'<rect x="{pad}" y="{pad}" width="{width - 2*pad}" height="{height - 2*pad}" fill="none" stroke="#45475a" stroke-width="1"/>')

    # Draw elements
    w_draw = width - 2 * pad
    h_draw = height - 2 * pad
    for p in f.plots:
        pts = []
        for x, y in zip(p.get("x", []), p.get("y", [])):
            sx = pad + (x - min_x) / (max_x - min_x) * w_draw
            sy = height - pad - (y - min_y) / (max_y - min_y) * h_draw
            pts.append((sx, sy))
        if p["type"] in ("line", "line3d"):
            d_str = " ".join(f"{'M' if i==0 else 'L'} {sx:.1f} {sy:.1f}" for i, (sx, sy) in enumerate(pts))
            svg.append(f'<path d="{d_str}" fill="none" stroke="{p["color"]}" stroke-width="2"/>')
        elif p["type"] in ("scatter", "scatter3d"):
            for sx, sy in pts:
                svg.append(f'<circle cx="{sx:.1f}" cy="{sy:.1f}" r="4" fill="{p["color"]}"/>')
        elif p["type"] == "bar":
            for sx, sy in pts:
                svg.append(f'<rect x="{sx-10}" y="{sy}" width="20" height="{height - pad - sy}" fill="{p["color"]}"/>')

    svg.append("</svg>")
    return "\n".join(svg)


def _show_tk_plot(f, width=760, height=480, blocking=True):
    from ._win_runtime import get_tk
    tk = get_tk()
    if tk is None:
        return False

    all_x, all_y = [], []
    for p in f.plots:
        all_x.extend(p.get("x", []))
        all_y.extend(p.get("y", []))
    min_x = min(all_x) if all_x else 0.0
    max_x = max(all_x) if all_x else 1.0
    min_y = min(all_y) if all_y else 0.0
    max_y = max(all_y) if all_y else 1.0
    if min_x == max_x:
        max_x += 1.0
    if min_y == max_y:
        max_y += 1.0

    root = tk.Tk()
    root.title(f.plot_title or "Xplotlib Figure")
    root.configure(bg="#0f172a")

    bar = tk.Frame(root, bg="#1e293b", padx=10, pady=6)
    bar.pack(fill="x")
    status = tk.Label(bar, text="Hover plot for coordinates", bg="#1e293b", fg="#94a3b8", font=("Consolas", 9))
    status.pack(side="left")

    def _save():
        from tkinter import filedialog
        p = filedialog.asksaveasfilename(defaultextension=".svg", filetypes=[("SVG", "*.svg")])
        if p:
            savefig(p, f)

    tk.Button(bar, text="Save SVG", command=_save, bg="#3b82f6", fg="#fff", relief="flat", padx=10, pady=2).pack(side="right")

    cv = tk.Canvas(root, width=width, height=height, bg="#0b1120", highlightthickness=0)
    cv.pack(fill="both", expand=True)

    pad = 58
    w_draw = width - 2 * pad
    h_draw = height - 2 * pad

    if f.plot_title:
        cv.create_text(width / 2, 24, text=f.plot_title, fill="#f8fafc", font=("Segoe UI", 13, "bold"))

    # Grid & axes
    for i in range(5):
        gx = pad + i * w_draw / 4
        gy = pad + i * h_draw / 4
        if f.show_grid:
            cv.create_line(gx, pad, gx, height - pad, fill="#1e293b", dash=(3, 3))
            cv.create_line(pad, gy, width - pad, gy, fill="#1e293b", dash=(3, 3))
        xv = min_x + i * (max_x - min_x) / 4
        yv = max_y - i * (max_y - min_y) / 4
        cv.create_text(gx, height - pad + 16, text=f"{xv:.2g}", fill="#94a3b8", font=("Consolas", 8))
        cv.create_text(pad - 10, gy, text=f"{yv:.2g}", fill="#94a3b8", font=("Consolas", 8), anchor="e")

    cv.create_rectangle(pad, pad, width - pad, height - pad, outline="#475569")

    def to_px(x, y):
        return (
            pad + (x - min_x) / (max_x - min_x) * w_draw,
            height - pad - (y - min_y) / (max_y - min_y) * h_draw,
        )

    for p in f.plots:
        col = p.get("color", "#38bdf8")
        pts = [to_px(x, y) for x, y in zip(p.get("x", []), p.get("y", []))]
        pt_kind = p.get("type", "line")
        if pt_kind in ("line", "line3d") and len(pts) >= 2:
            flat = [v for xy in pts for v in xy]
            cv.create_line(*flat, fill=col, width=2, smooth=False)
        elif pt_kind in ("scatter", "scatter3d"):
            for sx, sy in pts:
                cv.create_oval(sx - 4, sy - 4, sx + 4, sy + 4, fill=col, outline="")
        elif pt_kind == "bar":
            for sx, sy in pts:
                cv.create_rectangle(sx - 10, sy, sx + 10, height - pad, fill=col, outline="")
        elif pt_kind == "errorbar":
            for (sx, sy), yv, ye in zip(pts, p.get("y", []), p.get("yerr", [])):
                _, sy_hi = to_px(min_x, yv + ye)
                _, sy_lo = to_px(min_x, yv - ye)
                cv.create_line(sx, sy_hi, sx, sy_lo, fill=col, width=2)
                cv.create_oval(sx - 3, sy - 3, sx + 3, sy + 3, fill=col, outline="")

    def _hover(e):
        if pad <= e.x <= width - pad and pad <= e.y <= height - pad:
            dx = min_x + (e.x - pad) / w_draw * (max_x - min_x)
            dy = max_y - (e.y - pad) / h_draw * (max_y - min_y)
            status.configure(text=f"x = {dx:.4g},  y = {dy:.4g}")

    cv.bind("<Motion>", _hover)

    if getattr(f, "is_animated", False) and len(getattr(f, "frames", [])) > 1:
        frame_state = {"idx": 0}
        def _step():
            if not root.winfo_exists():
                return
            frame_state["idx"] = (frame_state["idx"] + 1) % len(f.frames)
            fr = f.frames[frame_state["idx"]]
            cv.delete("anim_curve")
            for p in fr.plots:
                pts = [to_px(x, y) for x, y in zip(p.get("x", []), p.get("y", []))]
                if len(pts) >= 2:
                    flat = [v for xy in pts for v in xy]
                    cv.create_line(*flat, fill=p.get("color", "#a78bfa"), width=2.5, tags="anim_curve")
            root.after(max(30, int(getattr(f, "interval", 80))), _step)
        root.after(max(30, int(getattr(f, "interval", 80))), _step)

    if blocking:
        root.mainloop()
    else:
        root.update()
    return True


def _show_matplotlib(f, blocking=True, save_path=None):
    from ._win_runtime import has_display
    if save_path is None and not has_display():
        return False
    try:
        import matplotlib
        if save_path is not None and not has_display():
            matplotlib.use("Agg")
        import matplotlib.pyplot as plt
        from matplotlib import animation as mpl_anim
    except Exception:
        return False

    fig = plt.figure(figsize=(8.5, 5.2))
    if f.is_3d:
        ax = fig.add_subplot(111, projection="3d")
        for p in f.plots:
            pt = p.get("type")
            if pt == "line3d":
                xs = p.get("x3", p.get("x", []))
                ys = p.get("y3", p.get("y", []))
                zs = p.get("z", [0] * len(xs))
                ax.plot(xs, ys, zs, color=p.get("color", "#38bdf8"), label=p.get("label") or None)
            elif pt == "scatter3d":
                xs = p.get("x3", p.get("x", []))
                ys = p.get("y3", p.get("y", []))
                zs = p.get("z", [0] * len(xs))
                ax.scatter(xs, ys, zs, s=p.get("size", 20), c=p.get("color", "#f59e0b"), label=p.get("label") or None)
            elif pt == "surface3d":
                try:
                    import numpy as _np
                    ax.plot_surface(_np.array(p["X"]), _np.array(p["Y"]), _np.array(p["Z"]), cmap=p.get("cmap", "viridis"))
                except Exception:
                    pass
        if f.zlabel_str:
            ax.set_zlabel(f.zlabel_str)
    else:
        ax = fig.add_subplot(111)
        for p in f.plots:
            pt = p.get("type", "line")
            lbl = p.get("label") or None
            col = p.get("color", "#3b82f6")
            if pt == "line":
                ax.plot(p["x"], p["y"], color=col, linestyle=p.get("linestyle", "-") or "-",
                        marker=p.get("marker", "") or None, label=lbl)
            elif pt == "scatter":
                ax.scatter(p["x"], p["y"], s=p.get("size", 20), c=col, label=lbl)
            elif pt == "bar":
                ax.bar(p["x"], p["y"], width=p.get("width", 0.8), color=col, label=lbl)
            elif pt == "errorbar":
                ax.errorbar(p["x"], p["y"], yerr=p.get("yerr"), color=col, fmt="o-", label=lbl)

    if f.plot_title:
        ax.set_title(f.plot_title)
    if f.xlabel_str:
        ax.set_xlabel(f.xlabel_str)
    if f.ylabel_str:
        ax.set_ylabel(f.ylabel_str)
    if not f.is_3d:
        ax.grid(bool(f.show_grid), alpha=0.3)
    handles, labels = ax.get_legend_handles_labels()
    if labels:
        ax.legend()

    anim_ref = None
    if f.is_animated and len(f.frames) > 1 and not f.is_3d:
        line_obj, = ax.plot([], [], color="#a78bfa", linewidth=2)
        def _upd(idx):
            fr = f.frames[idx]
            if fr.plots:
                line_obj.set_data(fr.plots[0]["x"], fr.plots[0]["y"])
            return (line_obj,)
        anim_ref = mpl_anim.FuncAnimation(fig, _upd, frames=len(f.frames), interval=max(30, int(f.interval)), blit=False)

    fig.tight_layout()
    if save_path is not None:
        fig.savefig(save_path)
        plt.close(fig)
        return True
    plt.show(block=blocking)
    _ = anim_ref
    return True


def show(fig=None, blocking=True):
    """Displays plot using matplotlib (if installed), native tkinter window, or ASCII fallback."""
    f = fig or _CURRENT_FIG
    mark_shown(f)
    if _show_matplotlib(f, blocking=blocking):
        return f
    if _show_tk_plot(f, blocking=blocking):
        return f
    ascii_out = render_ascii(f)
    print(ascii_out)
    return f


def savefig(path, fig=None):
    f = fig or _CURRENT_FIG
    if not str(path).lower().endswith(".svg") and _show_matplotlib(f, blocking=False, save_path=path):
        print(f"[Xplotlib/matplotlib] Plot saved to '{path}'")
        return
    svg_data = render_svg(f)
    with open(path, "w", encoding="utf-8") as fp:
        fp.write(svg_data)
    print(f"[Xplotlib] Plot saved to '{path}'")


def plot_2d(xs, ys, plot_title="2D Plot", xl="x", yl="y"):
    plot(xs, ys, label=plot_title)
    _CURRENT_FIG.plot_title = plot_title
    _CURRENT_FIG.xlabel_str = xl
    _CURRENT_FIG.ylabel_str = yl
    return {
        "title": plot_title,
        "points": len(xs),
        "x_range": [min(xs), max(xs)] if xs else [0, 0],
        "y_range": [min(ys), max(ys)] if ys else [0, 0]
    }


def plot_3d(grid_z, plot_title="3D Surface"):
    rows = len(grid_z)
    cols = len(grid_z[0]) if rows > 0 else 0
    _CURRENT_FIG.is_3d = True
    _CURRENT_FIG.plot_title = plot_title
    # Isometric wireframe projection onto 2D lines for native Tk canvas rendering
    for r in range(rows):
        xs, ys = [], []
        for c in range(cols):
            z = float(grid_z[r][c])
            xs.append(c - r * 0.65)
            ys.append(z + (c + r) * 0.35)
        if xs:
            plot(xs, ys, color="#38bdf8")
    for c in range(cols):
        xs, ys = [], []
        for r in range(rows):
            z = float(grid_z[r][c])
            xs.append(c - r * 0.65)
            ys.append(z + (c + r) * 0.35)
        if xs:
            plot(xs, ys, color="#818cf8")
    register_window(_CURRENT_FIG)
    return {
        "title": plot_title,
        "rows": rows,
        "cols": cols
    }


def plot_4d_animated(plot_title="4D Hyperplot", frames=10):
    _CURRENT_FIG.is_animated = True
    _CURRENT_FIG.plot_title = plot_title
    _CURRENT_FIG.frames = []
    xs = [i * 0.25 for i in range(41)]
    for f_idx in range(max(1, int(frames))):
        phase = f_idx * 0.6
        ys = [math.sin(x + phase) * math.cos(0.4 * x - phase * 0.5) for x in xs]
        fig = Figure()
        fig.plot_title = f"{plot_title} (t={f_idx})"
        fig.plots.append({"type": "line", "x": xs, "y": ys, "color": "#a78bfa", "label": f"t={f_idx}"})
        _CURRENT_FIG.frames.append(fig)
    if _CURRENT_FIG.frames:
        _CURRENT_FIG.plots = list(_CURRENT_FIG.frames[0].plots)
    register_window(_CURRENT_FIG)
    return {
        "title": plot_title,
        "frames": frames,
        "status": "ready"
    }

def pie(values, labels=None, colors=None):
    """Creates a pie chart specification."""
    total = sum(values)
    labels = labels or [f"Slice {i+1}" for i in range(len(values))]
    default_colors = ["#38bdf8", "#818cf8", "#c084fc", "#f472b6", "#34d399", "#fbbf24", "#f87171"]
    colors = colors or [default_colors[i % len(default_colors)] for i in range(len(values))]
    slices = []
    curr_ang = 0.0
    for v, l, c in zip(values, labels, colors):
        fraction = v / total if total > 0 else 0
        ang = fraction * 360.0
        slices.append({"label": l, "value": v, "fraction": fraction, "start_angle": curr_ang, "angle": ang, "color": c})
        curr_ang += ang
    return {"type": "pie", "slices": slices, "total": total}

def step_plot(x, y, label="", color="#06b6d4"):
    """Step / staircase plot."""
    global _CURRENT_FIG
    _CURRENT_FIG.plots.append({
        "type": "step", "x": list(x), "y": list(y),
        "label": label, "color": color
    })

def area_plot(x, y, label="", color="#3b82f6", alpha=0.3):
    """Filled area plot under the curve."""
    global _CURRENT_FIG
    _CURRENT_FIG.plots.append({
        "type": "area", "x": list(x), "y": list(y),
        "label": label, "color": color, "alpha": alpha
    })

def box_plot(data_sets, labels=None):
    """Computes quartiles and box-plot statistics for data series."""
    labels = labels or [f"Group {i+1}" for i in range(len(data_sets))]
    boxes = []
    for d, l in zip(data_sets, labels):
        s = sorted(d)
        n = len(s)
        q1 = s[int(n * 0.25)] if n else 0
        median = s[int(n * 0.5)] if n else 0
        q3 = s[int(n * 0.75)] if n else 0
        iqr = q3 - q1
        min_v = max(s[0], q1 - 1.5 * iqr) if n else 0
        max_v = min(s[-1], q3 + 1.5 * iqr) if n else 0
        boxes.append({"label": l, "min": min_v, "q1": q1, "median": median, "q3": q3, "max": max_v})
    return {"type": "boxplot", "boxes": boxes}

def heatmap(matrix, cmap="viridis"):
    """Creates a 2D density heatmap representation."""
    rows = len(matrix)
    cols = len(matrix[0]) if rows > 0 else 0
    all_vals = [v for row in matrix for v in row]
    min_v = min(all_vals) if all_vals else 0
    max_v = max(all_vals) if all_vals else 1
    return {
        "type": "heatmap",
        "rows": rows, "cols": cols,
        "min": min_v, "max": max_v,
        "data": matrix, "cmap": cmap
    }

def errorbar(x, y, yerr, label="", color="#ef4444"):
    """Plot with error bars."""
    global _CURRENT_FIG
    _CURRENT_FIG.plots.append({
        "type": "errorbar", "x": list(x), "y": list(y), "yerr": list(yerr),
        "label": label, "color": color
    })

# --- v0.5.0 Level-Up: Radar, Polar, Candlestick, Sparkline & Interactive HTML ---
def radar_chart(labels, values, title_text="Radar Chart", color="#38bdf8"):
    global _CURRENT_FIG
    n = len(labels)
    cx, cy, r = 200, 170, 110
    max_v = max(values) if values and max(values) > 0 else 1.0
    pts = []
    for i, v in enumerate(values):
        ang = -math.pi / 2 + 2 * math.pi * i / max(1, n)
        rr = r * (float(v) / max_v)
        pts.append(f"{cx + rr * math.cos(ang):.1f},{cy + rr * math.sin(ang):.1f}")
    rings = "".join(f'<circle cx="{cx}" cy="{cy}" r="{r * f:.1f}" fill="none" stroke="#334155" stroke-dasharray="3,3"/>' for f in (0.25, 0.5, 0.75, 1.0))
    axes = "".join(
        f'<line x1="{cx}" y1="{cy}" x2="{cx + r * math.cos(-math.pi/2 + 2*math.pi*i/max(1,n)):.1f}" y2="{cy + r * math.sin(-math.pi/2 + 2*math.pi*i/max(1,n)):.1f}" stroke="#475569"/>'
        f'<text x="{cx + (r+18) * math.cos(-math.pi/2 + 2*math.pi*i/max(1,n)):.1f}" y="{cy + (r+18) * math.sin(-math.pi/2 + 2*math.pi*i/max(1,n)):.1f}" fill="#e2e8f0" font-size="11" text-anchor="middle">{lbl}</text>'
        for i, lbl in enumerate(labels)
    )
    svg = (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="400" height="340" style="background:#0f172a;border-radius:12px;">'
        f'<text x="{cx}" y="26" fill="#f8fafc" font-size="14" font-weight="bold" text-anchor="middle">{title_text}</text>'
        f'{rings}{axes}'
        f'<polygon points="{" ".join(pts)}" fill="{color}" fill-opacity="0.3" stroke="{color}" stroke-width="2"/>'
        f'</svg>'
    )
    _CURRENT_FIG.title_text = title_text
    return svg

def polar_plot(theta, r_vals, label="Polar", color="#a855f7"):
    x = [r * math.cos(t) for t, r in zip(theta, r_vals)]
    y = [r * math.sin(t) for t, r in zip(theta, r_vals)]
    plot(x, y, label=label, color=color)

def candlestick(opens, highs, lows, closes):
    global _CURRENT_FIG
    _CURRENT_FIG.plots.append({
        "type": "candlestick", "o": list(opens), "h": list(highs), "l": list(lows), "c": list(closes)
    })

def sparkline_ascii(values):
    ticks = "▁▂▃▄▅▆▇█"
    vals = [float(v) for v in values]
    if not vals:
        return ""
    lo, hi = min(vals), max(vals)
    rng = hi - lo if hi != lo else 1.0
    return "".join(ticks[min(len(ticks) - 1, int((v - lo) / rng * (len(ticks) - 1)))] for v in vals)

def export_html(filename="plot.html"):
    svg = render_svg()
    html = f"<!doctype html><html><body style='margin:0;background:#0b1120;display:grid;place-items:center;min-height:100vh'>{svg}</body></html>"
    with open(filename, "w", encoding="utf-8") as f:
        f.write(html)
    return filename

EXPORT = XModule(
    "Xplotlib",
    figure=figure, plot=plot, scatter=scatter, bar=bar, hist=hist,
    plot3d=plot3d, scatter3d=scatter3d, surface3d=surface3d,
    animate=animate, title=title, xlabel=xlabel, ylabel=ylabel, zlabel=zlabel,
    grid=grid, render_ascii=render_ascii, render_svg=render_svg,
    show=show, savefig=savefig, export_html=export_html,
    plot_2d=plot_2d, plot_3d=plot_3d, plot_4d_animated=plot_4d_animated,
    pie=pie, step_plot=step_plot, area_plot=area_plot, box_plot=box_plot, heatmap=heatmap, errorbar=errorbar,
    radar_chart=radar_chart, polar_plot=polar_plot, candlestick=candlestick, sparkline_ascii=sparkline_ascii
)

