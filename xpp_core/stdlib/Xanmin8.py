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
        super().__init__(0, 0, color)
        self.x_min, self.x_max, self.length = x_min, x_max, length

    def to_svg(self):
        half = self.length / 2
        return f'<line x1="{-half}" y1="0" x2="{half}" y2="0" stroke="{self.color}" stroke-width="2"/>'

class Axes(MObject):
    def __init__(self, x_range=(-5, 5), y_range=(-3, 3), width=560, height=320, color="#64748b"):
        super().__init__(0, 0, color)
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

    def to_svg(self):
        ax = f'<line x1="{-self.width/2}" y1="0" x2="{self.width/2}" y2="0" stroke="{self.color}" stroke-width="1.5"/>'
        ay = f'<line x1="0" y1="{-self.height/2}" x2="0" y2="{self.height/2}" stroke="{self.color}" stroke-width="1.5"/>'
        return ax + ay + "".join(self.curves)

class Vector(Arrow):
    pass

class Brace(MObject):
    def __init__(self, target, label="", color="#fbbf24"):
        super().__init__(getattr(target, "x", 0), getattr(target, "y", 0) + 40, color)
        self.label = label

    def to_svg(self):
        return f'<text x="{self.x}" y="{self.y}" fill="{self.color}" font-size="14" text-anchor="middle">{self.label}</text>'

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
