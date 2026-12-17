"""
Xanmin8 - Mathematical Animation Engine for X++ (Manim counterpart)
Creates cinematic mathematical animations, vector MObjects (Circle, Square,
MathTex, Axes, Text), geometric transforms, and renders SVG/HTML/video timelines.
"""

import math
import os
from . import XModule

try:
    import manim as _manim
except Exception:
    _manim = None

class MObject:
    """Base class for all Mathematical Objects."""
    def __init__(self, obj_type="MObject", color="#ffffff"):
        self.type = obj_type
        self.color = color
        self.opacity = 1.0
        self.position = [0.0, 0.0, 0.0]
        self.scale_factor = 1.0
        self.rotation_angle = 0.0
        self.points = []

    def shift(self, vector):
        for i in range(min(3, len(vector))):
            self.position[i] += vector[i]
        return self

    def scale(self, factor):
        self.scale_factor *= factor
        return self

    def rotate(self, angle):
        self.rotation_angle += angle
        return self

    def set_color(self, color):
        self.color = color
        return self

    def to_svg(self, t=1.0):
        return f'<g transform="translate({self.position[0]}, {self.position[1]}) rotate({math.degrees(self.rotation_angle)}) scale({self.scale_factor})" opacity="{self.opacity}"></g>'

    def __getitem__(self, item):
        if item == "side": return getattr(self, "side_length", 2.0)
        if item == "tex": return getattr(self, "tex", getattr(self, "text", ""))
        if item == "text": return getattr(self, "text", getattr(self, "tex", ""))
        if hasattr(self, item): return getattr(self, item)
        raise KeyError(item)

    def __repr__(self):
        return f"<{self.type} pos={self.position} color={self.color}>"


class Circle(MObject):
    def __init__(self, radius=1.0, color="#58C4DD"):
        super().__init__("Circle", color)
        self.radius = radius

    def to_svg(self, t=1.0):
        r = self.radius * self.scale_factor
        return f'<circle cx="{self.position[0]}" cy="{self.position[1]}" r="{r}" stroke="{self.color}" stroke-width="2" fill="none" opacity="{self.opacity}"/>'


class Square(MObject):
    def __init__(self, side_length=2.0, color="#FC6255"):
        super().__init__("Square", color)
        self.side_length = side_length

    def to_svg(self, t=1.0):
        s = self.side_length * self.scale_factor
        return f'<rect x="{self.position[0] - s/2}" y="{self.position[1] - s/2}" width="{s}" height="{s}" stroke="{self.color}" stroke-width="2" fill="none" opacity="{self.opacity}"/>'


class Line(MObject):
    def __init__(self, start=(-1, 0, 0), end=(1, 0, 0), color="#FFFF00"):
        super().__init__("Line", color)
        self.start = list(start)
        self.end = list(end)

    def to_svg(self, t=1.0):
        return f'<line x1="{self.start[0]}" y1="{self.start[1]}" x2="{self.end[0]}" y2="{self.end[1]}" stroke="{self.color}" stroke-width="2" opacity="{self.opacity}"/>'


class Text(MObject):
    def __init__(self, text_str, font_size=24, color="#FFFFFF"):
        super().__init__("Text", color)
        self.text_str = text_str
        self.font_size = font_size

    def to_svg(self, t=1.0):
        return f'<text x="{self.position[0]}" y="{self.position[1]}" fill="{self.color}" font-size="{self.font_size}" font-family="monospace" opacity="{self.opacity}">{self.text_str}</text>'


class MathTex(Text):
    def __init__(self, latex_str, font_size=28, color="#FFFF00"):
        super().__init__(latex_str, font_size, color)
        self.type = "MathTex"


class Rectangle(MObject):
    def __init__(self, width=4.0, height=2.0, color="#FFFF00"):
        super().__init__("Rectangle", color)
        self.width = width
        self.height = height

    def to_svg(self, t=1.0):
        w = self.width * self.scale_factor
        h = self.height * self.scale_factor
        return f'<rect x="{self.position[0] - w/2}" y="{self.position[1] - h/2}" width="{w}" height="{h}" stroke="{self.color}" stroke-width="2" fill="none" opacity="{self.opacity}"/>'


class Dot(MObject):
    def __init__(self, point=None, radius=0.1, color="#FFFFFF"):
        super().__init__("Dot", color)
        self.radius = radius
        if point:
            for i in range(min(3, len(point))):
                self.position[i] = point[i]

    def to_svg(self, t=1.0):
        r = self.radius * self.scale_factor * 10
        return f'<circle cx="{self.position[0]}" cy="{self.position[1]}" r="{r}" fill="{self.color}" opacity="{self.opacity}"/>'


class Arrow(MObject):
    def __init__(self, start=None, end=None, color="#FC6255"):
        super().__init__("Arrow", color)
        self.start = start or [-1.0, 0.0, 0.0]
        self.end = end or [1.0, 0.0, 0.0]

    def to_svg(self, t=1.0):
        return f'<line x1="{self.start[0]}" y1="{self.start[1]}" x2="{self.end[0]}" y2="{self.end[1]}" stroke="{self.color}" stroke-width="3" marker-end="url(#arrow)" opacity="{self.opacity}"/>'


class Polygon(MObject):
    def __init__(self, vertices=None, color="#83C167"):
        super().__init__("Polygon", color)
        self.vertices = vertices or [[0, 1], [-1, -1], [1, -1]]

    def to_svg(self, t=1.0):
        pts = " ".join(f"{v[0]},{v[1]}" for v in self.vertices)
        return f'<polygon points="{pts}" stroke="{self.color}" stroke-width="2" fill="none" opacity="{self.opacity}"/>'


# ---------------------------------------------------------------- Animations
class Animation:
    def __init__(self, mobject, run_time=1.0):
        self.mobject = mobject
        self.run_time = run_time

    def apply(self, alpha):
        pass


class Create(Animation):
    def apply(self, alpha):
        self.mobject.opacity = alpha


class FadeIn(Animation):
    def apply(self, alpha):
        self.mobject.opacity = alpha


class FadeOut(Animation):
    def apply(self, alpha):
        self.mobject.opacity = 1.0 - alpha


class Transform(Animation):
    def __init__(self, source_mobj, target_mobj, run_time=1.5):
        super().__init__(source_mobj, run_time)
        self.target = target_mobj

    def apply(self, alpha):
        for i in range(3):
            self.mobject.position[i] = (1 - alpha) * self.mobject.position[i] + alpha * self.target.position[i]
        self.mobject.scale_factor = (1 - alpha) * self.mobject.scale_factor + alpha * self.target.scale_factor


class RotateAnimation(Animation):
    def __init__(self, mobject, angle, run_time=1.0):
        super().__init__(mobject, run_time)
        self.angle = angle
        self._initial = mobject.rotation_angle

    def apply(self, alpha):
        self.mobject.rotation_angle = self._initial + alpha * self.angle


class ScaleAnimation(Animation):
    def __init__(self, mobject, factor, run_time=1.0):
        super().__init__(mobject, run_time)
        self.factor = factor
        self._initial = mobject.scale_factor

    def apply(self, alpha):
        self.mobject.scale_factor = (1 - alpha) * self._initial + alpha * (self._initial * self.factor)


class ShiftAnimation(Animation):
    def __init__(self, mobject, vector, run_time=1.0):
        super().__init__(mobject, run_time)
        self.vector = vector
        self._initial = list(mobject.position)

    def apply(self, alpha):
        for i in range(min(3, len(self.vector))):
            self.mobject.position[i] = self._initial[i] + alpha * self.vector[i]


def ease_in_out(t: float) -> float:
    """Smooth cubic hermite interpolation."""
    return t * t * (3.0 - 2.0 * t)

def ease_out_bounce(t: float) -> float:
    """Bounce easing curve."""
    if t < 1 / 2.75:
        return 7.5625 * t * t
    elif t < 2 / 2.75:
        t -= 1.5 / 2.75
        return 7.5625 * t * t + 0.75
    elif t < 2.5 / 2.75:
        t -= 2.25 / 2.75
        return 7.5625 * t * t + 0.9375
    else:
        t -= 2.625 / 2.75
        return 7.5625 * t * t + 0.984375



# ----------------------------------------------------------- Scene & Renderer
class Scene:
    def __init__(self, title="Xanmin8 Animation", width=800, height=450):
        self.title = title
        self.width = width
        self.height = height
        self.timeline = []
        self.mobjects = []
        from ._win_runtime import register_window
        register_window(self)

    def add(self, *mobjects):
        self.mobjects.extend(mobjects)
        return self

    def play(self, *animations):
        self.timeline.append({"type": "play", "anims": list(animations)})

    def wait(self, duration=1.0):
        self.timeline.append({"type": "wait", "duration": duration})

    def render(self, output_path="scene.html", fps=30):
        if str(output_path).lower().endswith(".mp4"):
            return self.render_mp4(output_path, fps=fps)
        svg_frames = []
        for mob in self.mobjects:
            svg_frames.append(mob.to_svg())

        html = f"""<!DOCTYPE html>
<html>
<head><title>{self.title}</title></head>
<body style="background:#111;display:flex;justify-content:center;align-items:center;height:100vh;margin:0;">
  <svg width="{self.width}" height="{self.height}" viewBox="-400 -225 800 450" style="background:#181825;border-radius:12px;">
    {''.join(svg_frames)}
  </svg>
</body>
</html>"""
        with open(output_path, "w", encoding="utf-8") as f:
            f.write(html)
        return output_path

    def _render_with_manim(self, output_path, fps=30):
        import manim as mn
        import shutil, tempfile

        tmpdir = tempfile.mkdtemp(prefix="xanim8_manim_")
        try:
            xpp_scene = self

            def _to_mn_mob(mob):
                col = getattr(mob, "color", "#58C4DD")
                pos = [float(mob.position[0]) / 60.0, float(mob.position[1]) / 60.0, 0.0]
                if isinstance(mob, Circle):
                    m = mn.Circle(radius=float(mob.radius), color=col)
                elif isinstance(mob, Dot):
                    m = mn.Dot(point=pos, radius=float(mob.radius), color=col)
                    return m
                elif isinstance(mob, Square):
                    m = mn.Square(side_length=float(mob.side_length), color=col)
                elif isinstance(mob, Rectangle):
                    m = mn.Rectangle(width=float(mob.width), height=float(mob.height), color=col)
                elif isinstance(mob, Line):
                    s = [float(mob.start[0]), float(mob.start[1]), 0.0]
                    e = [float(mob.end[0]), float(mob.end[1]), 0.0]
                    m = mn.Arrow(s, e, color=col) if isinstance(mob, (Arrow, Vector)) else mn.Line(s, e, color=col)
                elif isinstance(mob, Text):
                    m = mn.Text(str(mob.text_str), font_size=float(mob.font_size), color=col)
                elif isinstance(mob, MathTex):
                    m = mn.MathTex(str(mob.latex_str), color=col)
                elif isinstance(mob, Polygon) and mob.vertices:
                    pts = [[float(v[0]), float(v[1]), 0.0] for v in mob.vertices]
                    m = mn.Polygon(*pts, color=col)
                elif isinstance(mob, Axes):
                    m = mn.Axes(x_range=[mob.x_range[0], mob.x_range[1], 1], y_range=[mob.y_range[0], mob.y_range[1], 1])
                elif isinstance(mob, NumberLine):
                    m = mn.NumberLine(x_range=[mob.x_min, mob.x_max, 1])
                else:
                    m = mn.Circle(radius=1.0, color=col)
                m.move_to(pos)
                if mob.scale_factor != 1.0:
                    m.scale(mob.scale_factor)
                if mob.rotation_angle != 0.0:
                    m.rotate(mob.rotation_angle)
                return m

            def _to_mn_anim(a, mob_map):
                if isinstance(a, AnimationGroup):
                    return mn.AnimationGroup(*[_to_mn_anim(sub, mob_map) for sub in a.anims])
                m = mob_map.setdefault(id(a.mobject), _to_mn_mob(a.mobject))
                rt = float(getattr(a, "run_time", 1.0))
                if isinstance(a, Create):
                    return mn.Create(m, run_time=rt)
                if isinstance(a, FadeIn):
                    return mn.FadeIn(m, run_time=rt)
                if isinstance(a, FadeOut):
                    return mn.FadeOut(m, run_time=rt)
                if isinstance(a, Transform):
                    t_mob = mob_map.setdefault(id(a.target), _to_mn_mob(a.target))
                    return mn.Transform(m, t_mob, run_time=rt)
                if isinstance(a, RotateAnimation):
                    return mn.Rotate(m, angle=float(a.angle), run_time=rt)
                if isinstance(a, ScaleAnimation):
                    return m.animate(run_time=rt).scale(float(a.factor))
                if isinstance(a, ShiftAnimation):
                    v = [float(a.vector[0]) / 60.0, float(a.vector[1]) / 60.0, 0.0]
                    return m.animate(run_time=rt).shift(v)
                return mn.Wait(rt)

            class _XAnim8ManimScene(mn.Scene):
                def construct(self):
                    mob_map = {}
                    for mob in xpp_scene.mobjects:
                        mob_map[id(mob)] = _to_mn_mob(mob)
                    if not xpp_scene.timeline:
                        if mob_map:
                            self.add(*mob_map.values())
                        self.wait(1.5)
                        return
                    for item in xpp_scene.timeline:
                        if item["type"] == "wait":
                            self.wait(float(item.get("duration", 1.0)))
                        elif item["type"] == "play":
                            anims = [_to_mn_anim(a, mob_map) for a in item.get("anims", [])]
                            if anims:
                                self.play(*anims)

            out_abs = os.path.abspath(output_path)
            with mn.tempconfig({
                "media_dir": tmpdir,
                "output_file": os.path.splitext(os.path.basename(out_abs))[0],
                "frame_rate": int(fps),
                "pixel_width": int(self.width),
                "pixel_height": int(self.height),
                "verbosity": "WARNING",
            }):
                sc = _XAnim8ManimScene()
                sc.render()
                movie_path = sc.renderer.file_writer.movie_file_path
                if movie_path and os.path.exists(movie_path):
                    shutil.copy2(movie_path, out_abs)
                    print(f"[Xanim8/manim] Rendered MP4 to '{output_path}'")
                    return output_path
        finally:
            shutil.rmtree(tmpdir, ignore_errors=True)
        return None

    def render_mp4(self, output_path="scene.mp4", fps=30):
        import os, shutil, subprocess, tempfile

        # 1. Try real Manim backend first if installed
        try:
            import manim  # noqa: F401
            res = self._render_with_manim(output_path, fps=fps)
            if res:
                return res
        except Exception:
            pass

        ffmpeg = shutil.which("ffmpeg")
        if not ffmpeg:
            html_fallback = os.path.splitext(output_path)[0] + ".html"
            self.render(html_fallback)
            print(f"[Xanmin8] ffmpeg not found in PATH — saved HTML preview to '{html_fallback}'. Install ffmpeg to export .mp4.")
            return html_fallback

        w, h = int(self.width), int(self.height)
        if w % 2: w += 1
        if h % 2: h += 1
        cx_off, cy_off = w / 2.0, h / 2.0

        def _parse_hex(col):
            named = {"gold": (255, 215, 0), "white": (255, 255, 255), "red": (239, 68, 68),
                     "blue": (59, 130, 246), "green": (34, 197, 94), "cyan": (6, 182, 212),
                     "yellow": (250, 204, 21), "purple": (168, 85, 247)}
            c = str(col).strip().lower()
            if c in named:
                return named[c]
            if c.startswith("#") and len(c) == 7:
                return (int(c[1:3], 16), int(c[3:5], 16), int(c[5:7], 16))
            return (88, 196, 221)

        def _draw_pixel(buf, x, y, rgb, alpha):
            ix, iy = int(round(x)), int(round(y))
            if 0 <= ix < w and 0 <= iy < h:
                idx = (iy * w + ix) * 3
                a = max(0.0, min(1.0, alpha))
                buf[idx] = int(buf[idx] * (1 - a) + rgb[0] * a)
                buf[idx + 1] = int(buf[idx + 1] * (1 - a) + rgb[1] * a)
                buf[idx + 2] = int(buf[idx + 2] * (1 - a) + rgb[2] * a)

        def _draw_line(buf, x0, y0, x1, y1, rgb, alpha, thickness=2):
            steps = max(1, int(max(abs(x1 - x0), abs(y1 - y0)) * 1.5))
            for s in range(steps + 1):
                t = s / steps
                px = x0 + (x1 - x0) * t
                py = y0 + (y1 - y0) * t
                for dx in range(-thickness // 2, thickness // 2 + 1):
                    for dy in range(-thickness // 2, thickness // 2 + 1):
                        _draw_pixel(buf, px + dx, py + dy, rgb, alpha)

        def _draw_circle(buf, cx, cy, r, rgb, alpha, fill=False):
            if fill:
                r2 = r * r
                for py in range(max(0, int(cy - r)), min(h, int(cy + r) + 1)):
                    for px in range(max(0, int(cx - r)), min(w, int(cx + r) + 1)):
                        if (px - cx) ** 2 + (py - cy) ** 2 <= r2:
                            _draw_pixel(buf, px, py, rgb, alpha)
            else:
                segs = max(48, int(2 * math.pi * r))
                for s in range(segs):
                    ang = 2 * math.pi * s / segs
                    px = cx + r * math.cos(ang)
                    py = cy + r * math.sin(ang)
                    _draw_pixel(buf, px, py, rgb, alpha)
                    _draw_pixel(buf, px + 1, py, rgb, alpha)
                    _draw_pixel(buf, px, py + 1, rgb, alpha)

        def _rasterize_frame():
            bg = (24, 24, 37)  # #181825
            buf = bytearray(bg * (w * h))
            for mob in self.mobjects:
                alpha = getattr(mob, "opacity", 1.0)
                if alpha <= 0.01:
                    continue
                rgb = _parse_hex(getattr(mob, "color", "#58C4DD"))
                mx = cx_off + mob.position[0]
                my = cy_off - mob.position[1]
                if isinstance(mob, Circle):
                    _draw_circle(buf, mx, my, mob.radius * mob.scale_factor * 30, rgb, alpha)
                elif isinstance(mob, Dot):
                    _draw_circle(buf, mx, my, max(3.0, mob.radius * mob.scale_factor * 30), rgb, alpha, fill=True)
                elif isinstance(mob, Square):
                    s = mob.side_length * mob.scale_factor * 30 / 2.0
                    _draw_line(buf, mx - s, my - s, mx + s, my - s, rgb, alpha)
                    _draw_line(buf, mx + s, my - s, mx + s, my + s, rgb, alpha)
                    _draw_line(buf, mx + s, my + s, mx - s, my + s, rgb, alpha)
                    _draw_line(buf, mx - s, my + s, mx - s, my - s, rgb, alpha)
                elif isinstance(mob, Rectangle):
                    rw = mob.width * mob.scale_factor * 30 / 2.0
                    rh = mob.height * mob.scale_factor * 30 / 2.0
                    _draw_line(buf, mx - rw, my - rh, mx + rw, my - rh, rgb, alpha)
                    _draw_line(buf, mx + rw, my - rh, mx + rw, my + rh, rgb, alpha)
                    _draw_line(buf, mx + rw, my + rh, mx - rw, my + rh, rgb, alpha)
                    _draw_line(buf, mx - rw, my + rh, mx - rw, my - rh, rgb, alpha)
                elif isinstance(mob, Line):
                    _draw_line(buf, cx_off + mob.start[0] * 30, cy_off - mob.start[1] * 30,
                               cx_off + mob.end[0] * 30, cy_off - mob.end[1] * 30, rgb, alpha)
                elif isinstance(mob, Polygon) and len(mob.vertices) >= 2:
                    pts = [(cx_off + v[0] * 30, cy_off - v[1] * 30) for v in mob.vertices]
                    for i in range(len(pts)):
                        _draw_line(buf, pts[i][0], pts[i][1], pts[(i + 1) % len(pts)][0], pts[(i + 1) % len(pts)][1], rgb, alpha)
            return bytes(buf)

        tmpdir = tempfile.mkdtemp(prefix="xanmin8_mp4_")
        try:
            frame_idx = 0
            header = f"P6\n{w} {h}\n255\n".encode("ascii")
            timeline = self.timeline if self.timeline else [{"type": "wait", "duration": 2.0}]
            for item in timeline:
                if item["type"] == "wait":
                    n_frames = max(1, int(round(item.get("duration", 1.0) * fps)))
                    raw = _rasterize_frame()
                    for _ in range(n_frames):
                        with open(os.path.join(tmpdir, f"frame_{frame_idx:05d}.ppm"), "wb") as fp:
                            fp.write(header)
                            fp.write(raw)
                        frame_idx += 1
                elif item["type"] == "play":
                    anims = item.get("anims", [])
                    dur = max([getattr(a, "run_time", 1.0) for a in anims] or [1.0])
                    n_frames = max(2, int(round(dur * fps)))
                    for fi in range(n_frames):
                        alpha = fi / (n_frames - 1)
                        for a in anims:
                            a.apply(alpha)
                        raw = _rasterize_frame()
                        with open(os.path.join(tmpdir, f"frame_{frame_idx:05d}.ppm"), "wb") as fp:
                            fp.write(header)
                            fp.write(raw)
                        frame_idx += 1

            cmd = [
                ffmpeg, "-y", "-framerate", str(fps),
                "-i", os.path.join(tmpdir, "frame_%05d.ppm"),
                "-c:v", "libx264", "-pix_fmt", "yuv420p",
                output_path,
            ]
            res = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
            if res.returncode != 0:
                raise RuntimeError(res.stderr.decode("utf-8", errors="ignore"))
            print(f"[Xanmin8] Saved MP4 video to '{output_path}' ({frame_idx} frames @ {fps} fps)")
            return output_path
        finally:
            shutil.rmtree(tmpdir, ignore_errors=True)

    def render_svg(self):
        svg_frames = [mob.to_svg() for mob in self.mobjects]
        return (
            f'<svg xmlns="http://www.w3.org/2000/svg" width="{self.width}" height="{self.height}" '
            f'viewBox="-400 -225 800 450" style="background:#181825;border-radius:12px;">'
            f'{"".join(svg_frames)}</svg>'
        )

    def show(self, blocking=True):
        from ._win_runtime import get_tk, mark_shown
        mark_shown(self)
        tk = get_tk()
        if tk is None:
            print(f"[Xanmin8] Scene '{self.title}' ({len(self.mobjects)} mobjects, {len(self.timeline)} timeline steps)")
            return self

        root = tk.Tk()
        root.title(self.title)
        root.configure(bg="#0f172a")
        cv = tk.Canvas(root, width=self.width, height=self.height, bg="#181825", highlightthickness=0)
        cv.pack(fill="both", expand=True)

        bar = tk.Frame(root, bg="#1e293b", padx=10, pady=6)
        bar.pack(fill="x")
        step_lbl = tk.Label(bar, text="Playing...", bg="#1e293b", fg="#94a3b8", font=("Consolas", 9))
        step_lbl.pack(side="left")

        state = {"playing": True, "t": 0.0}

        def _toggle():
            state["playing"] = not state["playing"]
            btn.configure(text="Pause" if state["playing"] else "Play")

        def _save_mp4():
            from tkinter import filedialog
            p = filedialog.asksaveasfilename(defaultextension=".mp4", filetypes=[("MP4 Video", "*.mp4")])
            if p:
                self.render_mp4(p)

        tk.Button(bar, text="Save MP4", command=_save_mp4, bg="#10b981", fg="#fff", relief="flat", padx=10).pack(side="right", padx=(6, 0))
        btn = tk.Button(bar, text="Pause", command=_toggle, bg="#3b82f6", fg="#fff", relief="flat", padx=10)
        btn.pack(side="right")

        cx_off, cy_off = self.width / 2, self.height / 2

        def _draw():
            cv.delete("all")
            for mob in self.mobjects:
                mx = cx_off + mob.position[0]
                my = cy_off - mob.position[1]
                col = mob.color
                if isinstance(mob, Circle):
                    r = mob.radius * mob.scale_factor * 30
                    cv.create_oval(mx - r, my - r, mx + r, my + r, outline=col, width=2)
                elif isinstance(mob, Square):
                    s = mob.side_length * mob.scale_factor * 30 / 2
                    cv.create_rectangle(mx - s, my - s, mx + s, my + s, outline=col, width=2)
                elif isinstance(mob, Rectangle):
                    w = mob.width * mob.scale_factor * 30 / 2
                    h = mob.height * mob.scale_factor * 30 / 2
                    cv.create_rectangle(mx - w, my - h, mx + w, my + h, outline=col, width=2)
                elif isinstance(mob, Dot):
                    r = max(3, mob.radius * mob.scale_factor * 30)
                    cv.create_oval(mx - r, my - r, mx + r, my + r, fill=col, outline="")
                elif isinstance(mob, Text):
                    cv.create_text(mx, my, text=mob.text_str, fill=col, font=("Consolas", int(mob.font_size)))
                elif isinstance(mob, Line):
                    cv.create_line(cx_off + mob.start[0] * 30, cy_off - mob.start[1] * 30, cx_off + mob.end[0] * 30, cy_off - mob.end[1] * 30, fill=col, width=2)

        def _tick():
            if state["playing"] and self.timeline:
                idx = int(state["t"]) % len(self.timeline)
                alpha = state["t"] - int(state["t"])
                item = self.timeline[idx]
                if item["type"] == "play":
                    for a in item["anims"]:
                        a.apply(alpha)
                step_lbl.configure(text=f"Step {idx + 1}/{len(self.timeline)} (t={alpha:.2f})")
                state["t"] += 0.04
            _draw()
            root.after(33, _tick)

        _tick()
        if blocking:
            root.mainloop()
        else:
            root.update()
        return self

    def __getitem__(self, item):
        if hasattr(self, item): return getattr(self, item)
        raise KeyError(item)


def transform(source, target, duration=1.0):
    return {"from": source, "to": target, "duration": duration}


def render_svg(scene):
    if hasattr(scene, "render_svg"):
        return scene.render_svg()
    return f"<svg width='800' height='600'><text>Scene: {getattr(scene, 'title', '')}</text></svg>"


# --- v0.5.0 Level-Up: Axes, NumberLine, Vector, Brace & AnimationGroup ---
class NumberLine(MObject):
    def __init__(self, x_min=-5, x_max=5, length=500, color="#94a3b8"):
        super().__init__("NumberLine", color)
        self.x_min, self.x_max, self.length = x_min, x_max, length

    def to_svg(self, t=1.0):
        half = self.length / 2
        return f'<line x1="{-half}" y1="0" x2="{half}" y2="0" stroke="{self.color}" stroke-width="2"/>'

class Axes(MObject):
    def __init__(self, x_range=(-5, 5), y_range=(-3, 3), width=560, height=320, color="#64748b"):
        super().__init__("Axes", color)
        self.x_range, self.y_range, self.width, self.height = x_range, y_range, width, height
        self.curves = []

    def plot(self, fn, color="#38bdf8", steps=60):
        x0, x1 = self.x_range
        y0, y1 = self.y_range
        pts = []
        for i in range(steps + 1):
            x = x0 + (x1 - x0) * i / steps
            y = fn(x)
            sx = -self.width / 2 + (x - x0) / (x1 - x0) * self.width
            sy = self.height / 2 - (y - y0) / (y1 - y0) * self.height
            pts.append(f"{sx:.1f},{sy:.1f}")
        self.curves.append(f'<polyline points="{" ".join(pts)}" fill="none" stroke="{color}" stroke-width="2.5"/>')
        return self

    def to_svg(self, t=1.0):
        ax = f'<line x1="{-self.width/2}" y1="0" x2="{self.width/2}" y2="0" stroke="{self.color}" stroke-width="1.5"/>'
        ay = f'<line x1="0" y1="{-self.height/2}" x2="0" y2="{self.height/2}" stroke="{self.color}" stroke-width="1.5"/>'
        return ax + ay + "".join(self.curves)

class Vector(Arrow):
    pass

class Brace(MObject):
    def __init__(self, target, label="", color="#fbbf24"):
        super().__init__("Brace", color)
        self.position[0] = getattr(target, "position", [0, 0, 0])[0]
        self.position[1] = getattr(target, "position", [0, 0, 0])[1] + 40
        self.label = label

    def to_svg(self, t=1.0):
        return f'<text x="{self.position[0]}" y="{self.position[1]}" fill="{self.color}" font-size="14" text-anchor="middle">{self.label}</text>'

class AnimationGroup:
    def __init__(self, *anims):
        self.anims = list(anims)

def render_mp4(scene, output_path="scene.mp4", fps=30):
    if hasattr(scene, "render_mp4"):
        return scene.render_mp4(output_path=output_path, fps=fps)
    raise TypeError("Expected a Xanmin8.Scene instance")


EXPORT = XModule(
    "Xanim8",
    MObject=MObject, Circle=Circle, Square=Square, Line=Line, Text=Text, MathTex=MathTex,
    Rectangle=Rectangle, Dot=Dot, Arrow=Arrow, Polygon=Polygon,
    NumberLine=NumberLine, Axes=Axes, Vector=Vector, Brace=Brace, AnimationGroup=AnimationGroup,
    Animation=Animation, Create=Create, FadeIn=FadeIn, FadeOut=FadeOut, Transform=Transform,
    RotateAnimation=RotateAnimation, ScaleAnimation=ScaleAnimation, ShiftAnimation=ShiftAnimation,
    ease_in_out=ease_in_out, ease_out_bounce=ease_out_bounce,
    transform=transform, render_svg=render_svg, render_mp4=render_mp4,
    Scene=Scene
)
