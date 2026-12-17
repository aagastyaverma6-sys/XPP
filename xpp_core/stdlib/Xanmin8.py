"""
Xanmin8 - Mathematical Animation Engine for X++ (Manim counterpart)
Creates cinematic mathematical animations, vector MObjects (Circle, Square,
MathTex, Axes, Text), geometric transforms, and renders SVG/HTML/video timelines.
"""

import math
import os
from . import XModule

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

    def render(self, output_path="scene.html"):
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

EXPORT = XModule(
    "Xanmin8",
    MObject=MObject, Circle=Circle, Square=Square, Line=Line, Text=Text, MathTex=MathTex,
    Rectangle=Rectangle, Dot=Dot, Arrow=Arrow, Polygon=Polygon,
    NumberLine=NumberLine, Axes=Axes, Vector=Vector, Brace=Brace, AnimationGroup=AnimationGroup,
    Animation=Animation, Create=Create, FadeIn=FadeIn, FadeOut=FadeOut, Transform=Transform,
    RotateAnimation=RotateAnimation, ScaleAnimation=ScaleAnimation, ShiftAnimation=ShiftAnimation,
    ease_in_out=ease_in_out, ease_out_bounce=ease_out_bounce,
    transform=transform, render_svg=render_svg,
    Scene=Scene
)
