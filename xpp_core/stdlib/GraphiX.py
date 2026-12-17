"""
GraphiX - High-Performance 2D Vector & Native Canvas Graphics for X++ (v0.5.0)
Provides rendering primitives, real tkinter desktop canvas windows,
CSS styling, and export to SVG and HTML.
"""

import math
from . import XModule
from ._win_runtime import WebBridgeServer, get_tk, register_window, mark_shown

try:
    import tkinter as _tk
except Exception:
    _tk = None


class Canvas:
    def __init__(self, width=800, height=600, title="GraphiX Window"):
        self.width = width
        self.height = height
        self.title = title
        self.bg_color = "#0f172a"
        self.commands = []
        self.defs = []
        self.css_styles = {}
        self.transform_stack = []

    def clear(self, color="#0f172a"):
        self.bg_color = color
        self.commands = []
        self.defs = []

    def set_css(self, selector, css_dict_or_str):
        self.css_styles[selector] = css_dict_or_str

    def rect(self, x, y, w, h, style=None):
        self.commands.append({"type": "rect", "x": x, "y": y, "w": w, "h": h, "style": style or {}})

    def circle(self, cx, cy, r, style=None):
        self.commands.append({"type": "circle", "cx": cx, "cy": cy, "r": r, "style": style or {}})

    def line(self, x1, y1, x2, y2, style=None):
        self.commands.append({"type": "line", "x1": x1, "y1": y1, "x2": x2, "y2": y2, "style": style or {}})

    def polygon(self, points, style=None):
        self.commands.append({"type": "polygon", "points": points, "style": style or {}})

    def polyline(self, points, style=None):
        self.commands.append({"type": "polyline", "points": points, "style": style or {}})

    def arc(self, cx, cy, r, start_deg, end_deg, style=None):
        self.commands.append({"type": "arc", "cx": cx, "cy": cy, "r": r, "start": start_deg, "end": end_deg, "style": style or {}})

    def text(self, text_str, x, y, style=None):
        self.commands.append({"type": "text", "text": text_str, "x": x, "y": y, "style": style or {}})

    def path(self, d_string, style=None):
        self.commands.append({"type": "path", "d": d_string, "style": style or {}})

    def ellipse(self, cx, cy, rx, ry, style=None):
        self.commands.append({"type": "ellipse", "cx": cx, "cy": cy, "rx": rx, "ry": ry, "style": style or {}})

    def rounded_rect(self, x, y, w, h, rx=8, ry=8, style=None):
        self.commands.append({"type": "rounded_rect", "x": x, "y": y, "w": w, "h": h, "rx": rx, "ry": ry, "style": style or {}})

    def bezier_curve(self, x1, y1, cx1, cy1, cx2, cy2, x2, y2, style=None):
        d = f"M{x1},{y1} C{cx1},{cy1} {cx2},{cy2} {x2},{y2}"
        self.commands.append({
            "type": "bezier", "pts": (x1, y1, cx1, cy1, cx2, cy2, x2, y2), "d": d,
            "style": style or {"fill": "none", "stroke": "#38bdf8", "stroke_width": 2}
        })

    def star(self, cx, cy, spikes=5, outer_r=30, inner_r=15, style=None):
        points = []
        step = math.pi / spikes
        rot = -math.pi / 2
        for i in range(2 * spikes):
            r = outer_r if i % 2 == 0 else inner_r
            points.append((cx + math.cos(rot + i * step) * r, cy + math.sin(rot + i * step) * r))
        self.commands.append({"type": "polygon", "points": points, "style": style or {"fill": "#fbbf24"}})

    def grid(self, step_x=40, step_y=40, style=None):
        st = style or {"stroke": "#334155", "stroke_width": 1}
        for x in range(0, self.width, step_x):
            self.line(x, 0, x, self.height, st)
        for y in range(0, self.height, step_y):
            self.line(0, y, self.width, y, st)

    def to_svg(self):
        css_lines = []
        for sel, st in self.css_styles.items():
            body = "; ".join(f"{k.replace('_', '-')}: {v}" for k, v in st.items()) if isinstance(st, dict) else str(st)
            css_lines.append(f"{sel} {{ {body} }}")
        style_block = f"<style>\n{chr(10).join(css_lines)}\n</style>" if css_lines else ""

        svg = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{self.width}" height="{self.height}" style="background:{self.bg_color}; font-family:sans-serif;">']
        if self.defs:
            svg.append("<defs>" + "".join(self.defs) + "</defs>")
        if style_block:
            svg.append(style_block)

        for cmd in self.commands:
            st = cmd.get("style", {})
            st_str = "; ".join(f"{k.replace('_', '-')}: {v}" for k, v in st.items())
            st_attr = f' style="{st_str}"' if st_str else ""
            t = cmd["type"]

            if t == "rect":
                svg.append(f'<rect x="{cmd["x"]}" y="{cmd["y"]}" width="{cmd["w"]}" height="{cmd["h"]}" fill="{st.get("fill", "#3b82f6")}" stroke="{st.get("stroke", "none")}"{st_attr}/>')
            elif t == "circle":
                svg.append(f'<circle cx="{cmd["cx"]}" cy="{cmd["cy"]}" r="{cmd["r"]}" fill="{st.get("fill", "#ef4444")}" stroke="{st.get("stroke", "none")}"{st_attr}/>')
            elif t == "line":
                svg.append(f'<line x1="{cmd["x1"]}" y1="{cmd["y1"]}" x2="{cmd["x2"]}" y2="{cmd["y2"]}" stroke="{st.get("stroke", "#e2e8f0")}" stroke-width="{st.get("stroke_width", 2)}"{st_attr}/>')
            elif t == "polygon":
                pts_str = " ".join(f"{p[0]},{p[1]}" for p in cmd["points"])
                svg.append(f'<polygon points="{pts_str}" fill="{st.get("fill", "#10b981")}" stroke="{st.get("stroke", "none")}"{st_attr}/>')
            elif t == "polyline":
                pts_str = " ".join(f"{p[0]},{p[1]}" for p in cmd["points"])
                svg.append(f'<polyline points="{pts_str}" fill="none" stroke="{st.get("stroke", "#38bdf8")}" stroke-width="{st.get("stroke_width", 2)}"{st_attr}/>')
            elif t == "arc":
                a1, a2 = math.radians(cmd["start"]), math.radians(cmd["end"])
                cx, cy, r = cmd["cx"], cmd["cy"], cmd["r"]
                x1, y1 = cx + r * math.cos(a1), cy + r * math.sin(a1)
                x2, y2 = cx + r * math.cos(a2), cy + r * math.sin(a2)
                large = 1 if (cmd["end"] - cmd["start"]) % 360 > 180 else 0
                svg.append(f'<path d="M {x1:.2f} {y1:.2f} A {r} {r} 0 {large} 1 {x2:.2f} {y2:.2f}" fill="none" stroke="{st.get("stroke", "#f472b6")}" stroke-width="{st.get("stroke_width", 3)}"{st_attr}/>')
            elif t == "text":
                svg.append(f'<text x="{cmd["x"]}" y="{cmd["y"]}" fill="{st.get("fill", "#f8fafc")}" font-size="{st.get("font_size", 16)}"{st_attr}>{cmd["text"]}</text>')
            elif t == "ellipse":
                svg.append(f'<ellipse cx="{cmd["cx"]}" cy="{cmd["cy"]}" rx="{cmd["rx"]}" ry="{cmd["ry"]}" fill="{st.get("fill", "#a855f7")}" stroke="{st.get("stroke", "none")}"{st_attr}/>')
            elif t == "rounded_rect":
                svg.append(f'<rect x="{cmd["x"]}" y="{cmd["y"]}" width="{cmd["w"]}" height="{cmd["h"]}" rx="{cmd["rx"]}" ry="{cmd["ry"]}" fill="{st.get("fill", "#6366f1")}" stroke="{st.get("stroke", "none")}"{st_attr}/>')
            elif t in ("path", "bezier"):
                svg.append(f'<path d="{cmd["d"]}" fill="{st.get("fill", "none")}" stroke="{st.get("stroke", "#38bdf8")}" stroke-width="{st.get("stroke_width", 2)}"{st_attr}/>')

        svg.append("</svg>")
        return "\n".join(svg)

    def save_svg(self, path):
        with open(path, "w", encoding="utf-8") as f:
            f.write(self.to_svg())
        print(f"[GraphiX] Graphic saved to '{path}'")

    def _draw_on_tk(self, tk_canvas):
        for cmd in self.commands:
            st = cmd.get("style", {})
            t = cmd["type"]
            fill = st.get("fill", "")
            if fill == "none":
                fill = ""
            stroke = st.get("stroke", "")
            if stroke == "none":
                stroke = ""
            w = int(st.get("stroke_width", 2))

            if t in ("rect", "rounded_rect"):
                f_col = fill or ("#3b82f6" if t == "rect" else "#6366f1")
                tk_canvas.create_rectangle(cmd["x"], cmd["y"], cmd["x"] + cmd["w"], cmd["y"] + cmd["h"], fill=f_col, outline=stroke, width=w)
            elif t == "circle":
                cx, cy, r = cmd["cx"], cmd["cy"], cmd["r"]
                tk_canvas.create_oval(cx - r, cy - r, cx + r, cy + r, fill=fill or "#ef4444", outline=stroke, width=w)
            elif t == "ellipse":
                cx, cy, rx, ry = cmd["cx"], cmd["cy"], cmd["rx"], cmd["ry"]
                tk_canvas.create_oval(cx - rx, cy - ry, cx + rx, cy + ry, fill=fill or "#a855f7", outline=stroke, width=w)
            elif t == "line":
                tk_canvas.create_line(cmd["x1"], cmd["y1"], cmd["x2"], cmd["y2"], fill=stroke or "#e2e8f0", width=w)
            elif t == "polygon":
                flat = [v for p in cmd["points"] for v in p]
                if len(flat) >= 6:
                    tk_canvas.create_polygon(*flat, fill=fill or "#10b981", outline=stroke, width=w)
            elif t == "polyline":
                flat = [v for p in cmd["points"] for v in p]
                if len(flat) >= 4:
                    tk_canvas.create_line(*flat, fill=stroke or "#38bdf8", width=w)
            elif t == "arc":
                cx, cy, r = cmd["cx"], cmd["cy"], cmd["r"]
                extent = cmd["end"] - cmd["start"]
                tk_canvas.create_arc(cx - r, cy - r, cx + r, cy + r, start=-cmd["start"], extent=-extent, style="arc", outline=stroke or "#f472b6", width=w)
            elif t == "text":
                tk_canvas.create_text(cmd["x"], cmd["y"], text=str(cmd["text"]), fill=fill or "#f8fafc", font=("Segoe UI", int(st.get("font_size", 16))), anchor="nw")
            elif t == "bezier":
                x1, y1, cx1, cy1, cx2, cy2, x2, y2 = cmd["pts"]
                pts = []
                for i in range(25):
                    u = i / 24.0
                    m = 1.0 - u
                    bx = m**3 * x1 + 3 * m**2 * u * cx1 + 3 * m * u**2 * cx2 + u**3 * x2
                    by = m**3 * y1 + 3 * m**2 * u * cy1 + 3 * m * u**2 * cy2 + u**3 * y2
                    pts.extend((bx, by))
                tk_canvas.create_line(*pts, fill=stroke or "#38bdf8", width=w, smooth=True)

    def show(self, blocking=True):
        mark_shown(self)
        tk = get_tk()
        if tk is not None:
            root = tk.Tk()
            root.title(self.title)
            root.configure(bg="#0b1120")

            bar = tk.Frame(root, bg="#1e293b", padx=10, pady=6)
            bar.pack(fill="x")
            coord_lbl = tk.Label(bar, text=f"{self.width}x{self.height} | {len(self.commands)} elements", bg="#1e293b", fg="#94a3b8", font=("Consolas", 9))
            coord_lbl.pack(side="left")

            def _save():
                from tkinter import filedialog
                p = filedialog.asksaveasfilename(defaultextension=".svg", filetypes=[("SVG", "*.svg")])
                if p:
                    self.save_svg(p)

            tk.Button(bar, text="Export SVG", command=_save, bg="#3b82f6", fg="#fff", relief="flat", padx=10, pady=2).pack(side="right")

            cv = tk.Canvas(root, width=self.width, height=self.height, bg=self.bg_color, highlightthickness=0)
            cv.pack(fill="both", expand=True)
            cv.bind("<Motion>", lambda e: coord_lbl.configure(text=f"x={e.x}, y={e.y} | {len(self.commands)} elements"))
            self._draw_on_tk(cv)

            if blocking:
                root.mainloop()
            else:
                root.update()
            print(f"[GraphiX] Native canvas '{self.title}' rendered ({self.width}x{self.height}, {len(self.commands)} elements)")
            return self

        # Headless / web fallback
        print(f"[GraphiX] Canvas '{self.title}' rendered ({self.width}x{self.height}, {len(self.commands)} elements)")
        return self

    def __getitem__(self, item):
        if item == "elements":
            return self.commands
        if item == "css":
            return self.css_styles
        if hasattr(self, item):
            return getattr(self, item)
        raise KeyError(item)


_ACTIVE_CANVAS = Canvas()


def create_canvas(width=800, height=600, title="GraphiX Window"):
    global _ACTIVE_CANVAS
    _ACTIVE_CANVAS = Canvas(width, height, title)
    register_window(_ACTIVE_CANVAS)
    return _ACTIVE_CANVAS


def clear(color="#0f172a"):
    _ACTIVE_CANVAS.clear(color)


def rect(*args):
    if len(args) >= 5 and isinstance(args[0], Canvas):
        c, x, y, w, h = args[:5]
        style = args[5] if len(args) > 5 else None
        if isinstance(style, str):
            style = {"fill": style}
        c.rect(x, y, w, h, style)
    elif len(args) >= 4:
        x, y, w, h = args[:4]
        style = args[4] if len(args) > 4 else None
        if isinstance(style, str):
            style = {"fill": style}
        _ACTIVE_CANVAS.rect(x, y, w, h, style)


def circle(*args):
    if len(args) >= 4 and isinstance(args[0], Canvas):
        c, cx, cy, r = args[:4]
        style = args[4] if len(args) > 4 else None
        if isinstance(style, str):
            style = {"fill": style}
        c.circle(cx, cy, r, style)
    elif len(args) >= 3:
        cx, cy, r = args[:3]
        style = args[3] if len(args) > 3 else None
        if isinstance(style, str):
            style = {"fill": style}
        _ACTIVE_CANVAS.circle(cx, cy, r, style)


def line(*args):
    if len(args) >= 5 and isinstance(args[0], Canvas):
        c, x1, y1, x2, y2 = args[:5]
        style = args[5] if len(args) > 5 else None
        if isinstance(style, str):
            style = {"stroke": style}
        c.line(x1, y1, x2, y2, style)
    elif len(args) >= 4:
        x1, y1, x2, y2 = args[:4]
        style = args[4] if len(args) > 4 else None
        if isinstance(style, str):
            style = {"stroke": style}
        _ACTIVE_CANVAS.line(x1, y1, x2, y2, style)


def polygon(points, style=None):
    _ACTIVE_CANVAS.polygon(points, style)


def text(text_str, x, y, style=None):
    _ACTIVE_CANVAS.text(text_str, x, y, style)


def path(d_string, style=None):
    _ACTIVE_CANVAS.path(d_string, style)


def ellipse(cx, cy, rx, ry, style=None):
    _ACTIVE_CANVAS.ellipse(cx, cy, rx, ry, style)


def rounded_rect(x, y, w, h, rx=8, ry=8, style=None):
    _ACTIVE_CANVAS.rounded_rect(x, y, w, h, rx, ry, style)


def bezier_curve(x1, y1, cx1, cy1, cx2, cy2, x2, y2, style=None):
    _ACTIVE_CANVAS.bezier_curve(x1, y1, cx1, cy1, cx2, cy2, x2, y2, style)


def star(cx, cy, spikes=5, outer_r=30, inner_r=15, style=None):
    _ACTIVE_CANVAS.star(cx, cy, spikes, outer_r, inner_r, style)


def grid(step_x=40, step_y=40, style=None):
    _ACTIVE_CANVAS.grid(step_x, step_y, style)


def apply_css(*args):
    if len(args) == 2 and isinstance(args[0], Canvas):
        args[0].set_css("all", args[1])
    elif len(args) == 2:
        _ACTIVE_CANVAS.set_css(args[0], args[1])
    elif len(args) == 1:
        _ACTIVE_CANVAS.set_css("all", args[0])


def to_svg(c=None):
    target = c if isinstance(c, Canvas) else _ACTIVE_CANVAS
    return target.to_svg()


def show(blocking=True):
    return _ACTIVE_CANVAS.show(blocking=blocking)


def save_svg(filepath):
    _ACTIVE_CANVAS.save_svg(filepath)


def polyline(points, stroke="#38bdf8", stroke_width=2):
    _ACTIVE_CANVAS.polyline(points, {"stroke": stroke, "stroke_width": stroke_width})


def arc(cx, cy, r, start_deg, end_deg, stroke="#f472b6", stroke_width=3):
    _ACTIVE_CANVAS.arc(cx, cy, r, start_deg, end_deg, {"stroke": stroke, "stroke_width": stroke_width})


def linear_gradient(grad_id, c1, c2, x2="100%", y2="0%"):
    _ACTIVE_CANVAS.defs.append(
        f'<linearGradient id="{grad_id}" x1="0%" y1="0%" x2="{x2}" y2="{y2}">'
        f'<stop offset="0%" stop-color="{c1}"/><stop offset="100%" stop-color="{c2}"/></linearGradient>'
    )


def radial_gradient(grad_id, c1, c2):
    _ACTIVE_CANVAS.defs.append(
        f'<radialGradient id="{grad_id}">'
        f'<stop offset="0%" stop-color="{c1}"/><stop offset="100%" stop-color="{c2}"/></radialGradient>'
    )


def save_html(filepath="graphix.html"):
    svg = to_svg()
    with open(filepath, "w", encoding="utf-8") as f:
        f.write(f"<!doctype html><html><body style='margin:0;display:grid;place-items:center;min-height:100vh;background:#0b1120'>{svg}</body></html>")
    return filepath


EXPORT = XModule(
    "GraphiX",
    Canvas=Canvas, create_canvas=create_canvas, clear=clear,
    rect=rect, circle=circle, line=line, polygon=polygon, polyline=polyline, arc=arc,
    text=text, path=path, ellipse=ellipse, rounded_rect=rounded_rect, bezier_curve=bezier_curve,
    star=star, grid=grid, linear_gradient=linear_gradient, radial_gradient=radial_gradient,
    apply_css=apply_css, to_svg=to_svg, show=show, save_svg=save_svg, save_html=save_html,
)
