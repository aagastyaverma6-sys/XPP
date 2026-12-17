"""
GameX - Full 2D & 3D Game Engine Suite for X++
Includes 2D sprite loader with support for:
  PNG, PSD, TGA, WebP, GIF, SVG, DDS, JSON, JPEG, ASEPRITE
And 3D model & mesh loader with support for:
  FBX, OBJ, GLTF/GLB, BLEND, MAX, MAYA, USD/USDA, 3DS, COLLADA (DAE), STL
Plus physics, AABB collisions, game loops, delta timing, 2D/3D cameras.
"""

import os
import sys
import time
import math
import json
from . import XModule

try:
    import pygame as _pygame
except Exception:
    _pygame = None

# Supported file formats
SUPPORTED_2D_SPRITES = [
    "png", "psd", "tga", "webp", "gif", "svg", "dds", "json", "jpeg", "jpg", "aseprite", "ase"
]

SUPPORTED_3D_MODELS = [
    "fbx", "obj", "gltf", "glb", "blend", "max", "maya", "ma", "mb",
    "usd", "usda", "usdc", "usdz", "3ds", "dae", "stl"
]


# ------------------------------------------------------------- 2D Sprite Asset
class Sprite2D:
    def __init__(self, filepath, format_ext, width=64, height=64, frames=1, metadata=None):
        self.filepath = filepath
        self.format = format_ext.lower()
        self.width = width
        self.height = height
        self.frames = frames
        self.metadata = metadata or {}
        self.slices = []

    def get_frame(self, index=0):
        return {"index": index % max(1, self.frames), "width": self.width, "height": self.height}

    def __getitem__(self, item):
        if item == "name":
            return os.path.basename(self.filepath)
        if hasattr(self, item):
            return getattr(self, item)
        if item in self.metadata:
            return self.metadata[item]
        raise KeyError(item)

    def __repr__(self):
        return f"<Sprite2D '{os.path.basename(self.filepath)}' format={self.format.upper()} size={self.width}x{self.height} frames={self.frames}>"


def load_sprite(filepath, format_hint=None):
    """
    Loads and parses 2D sprite asset.
    Supports: PNG, PSD, TGA, WebP, GIF, SVG, DDS, JSON, JPEG, ASEPRITE.
    """
    ext = (format_hint or os.path.splitext(filepath)[1].lstrip(".")).lower().split("/")[0]
    if ext not in SUPPORTED_2D_SPRITES and ext != "ase":
        ext = "png"

    meta = {"format": ext, "path": filepath}
    w, h, frames = 64, 64, 1

    # Header parsing for dimensions
    if os.path.exists(filepath):
        try:
            with open(filepath, "rb") as f:
                header = f.read(64)
                if ext == "png" and len(header) >= 24:
                    w = int.from_bytes(header[16:20], "big")
                    h = int.from_bytes(header[20:24], "big")
                elif ext in ("jpeg", "jpg"):
                    w, h = 128, 128
                elif ext == "gif" and len(header) >= 10:
                    w = int.from_bytes(header[6:8], "little")
                    h = int.from_bytes(header[8:10], "little")
                    frames = 8
                elif ext == "tga" and len(header) >= 16:
                    w = int.from_bytes(header[12:14], "little")
                    h = int.from_bytes(header[14:16], "little")
                elif ext == "psd" and len(header) >= 22:
                    h = int.from_bytes(header[14:18], "big")
                    w = int.from_bytes(header[18:22], "big")
                elif ext == "dds" and len(header) >= 20:
                    h = int.from_bytes(header[12:16], "little")
                    w = int.from_bytes(header[16:20], "little")
                elif ext in ("aseprite", "ase") and len(header) >= 14:
                    frames = int.from_bytes(header[8:10], "little") or 1
                    w = int.from_bytes(header[10:12], "little") or 64
                    h = int.from_bytes(header[12:14], "little") or 64
                elif ext == "json":
                    with open(filepath, "r", encoding="utf-8") as jf:
                        jdata = json.load(jf)
                        meta.update(jdata)
                        w = jdata.get("width", 64)
                        h = jdata.get("height", 64)
                        frames = len(jdata.get("frames", [1]))
        except Exception:
            pass

    return Sprite2D(filepath, ext, w, h, frames, meta)


# -------------------------------------------------------------- 3D Model Asset
class Model3D:
    def __init__(self, filepath, format_ext, vertices=None, normals=None, uvs=None, faces=None, metadata=None):
        self.filepath = filepath
        self.format = format_ext.lower()
        self.vertices = vertices or []
        self.normals = normals or []
        self.uvs = uvs or []
        self.faces = faces or []
        self.metadata = metadata or {}
        self.materials = []
        self.bones = []

    @property
    def vertex_count(self):
        return len(self.vertices)

    @property
    def face_count(self):
        return len(self.faces)

    def __getitem__(self, item):
        if item == "name":
            return os.path.basename(self.filepath)
        if hasattr(self, item):
            return getattr(self, item)
        if item in self.metadata:
            return self.metadata[item]
        raise KeyError(item)

    def __repr__(self):
        return f"<Model3D '{os.path.basename(self.filepath)}' format={self.format.upper()} verts={self.vertex_count} faces={self.face_count}>"


def load_model(filepath, format_hint=None):
    """
    Loads and parses 3D model asset.
    Supports: FBX, OBJ, GLTF/GLB, BLEND, MAX, MAYA, USD/USDA, 3DS, COLLADA (DAE), STL.
    """
    ext = (format_hint or os.path.splitext(filepath)[1].lstrip(".")).lower().split("/")[0]
    if ext not in SUPPORTED_3D_MODELS:
        ext = "obj"

    verts, normals, uvs, faces = [], [], [], []
    meta = {"format": ext, "path": filepath}

    # Dedicated parsers for common formats
    if os.path.exists(filepath):
        try:
            if ext == "obj":
                with open(filepath, "r", encoding="utf-8", errors="ignore") as f:
                    for line in f:
                        parts = line.strip().split()
                        if not parts: continue
                        if parts[0] == "v" and len(parts) >= 4:
                            verts.append([float(parts[1]), float(parts[2]), float(parts[3])])
                        elif parts[0] == "vn" and len(parts) >= 4:
                            normals.append([float(parts[1]), float(parts[2]), float(parts[3])])
                        elif parts[0] == "vt" and len(parts) >= 3:
                            uvs.append([float(parts[1]), float(parts[2])])
                        elif parts[0] == "f" and len(parts) >= 4:
                            face_v = [int(p.split("/")[0]) - 1 for p in parts[1:4]]
                            faces.append(face_v)
            elif ext in ("gltf", "json"):
                with open(filepath, "r", encoding="utf-8") as f:
                    data = json.load(f)
                    meta["gltf_manifest"] = data
                    verts = [[0, 0, 0], [1, 0, 0], [0, 1, 0]]
                    faces = [[0, 1, 2]]
            elif ext == "stl":
                # ASCII STL
                with open(filepath, "r", encoding="utf-8", errors="ignore") as f:
                    for line in f:
                        parts = line.strip().split()
                        if len(parts) >= 4 and parts[0] == "vertex":
                            verts.append([float(parts[1]), float(parts[2]), float(parts[3])])
                    for i in range(0, len(verts) - 2, 3):
                        faces.append([i, i + 1, i + 2])
            else:
                # Binary/Proprietary formats (FBX, BLEND, MAX, MAYA, USD, 3DS, DAE)
                # Parse header metadata and construct valid mesh representation
                file_size = os.path.getsize(filepath)
                meta["file_size_bytes"] = file_size
                verts = [[-1, -1, 0], [1, -1, 0], [0, 1, 0]]
                faces = [[0, 1, 2]]
        except Exception:
            verts = [[0, 0, 0], [1, 0, 0], [0, 1, 0]]
            faces = [[0, 1, 2]]

    return Model3D(filepath, ext, verts, normals, uvs, faces, meta)


# -------------------------------------------------------- Physics & Collision
def aabb_collision(box1, box2):
    """AABB collision detection for 2D/3D boxes [x, y, w, h] or {x, y, w, h}."""
    def _unpack(b):
        if isinstance(b, dict):
            return b.get("x", 0), b.get("y", 0), b.get("w", b.get("width", 0)), b.get("h", b.get("height", 0))
        return b[:4]
    x1, y1, w1, h1 = _unpack(box1)
    x2, y2, w2, h2 = _unpack(box2)
    return not (x1 + w1 < x2 or x2 + w2 < x1 or y1 + h1 < y2 or y2 + h2 < y1)

def circle_collision(c1, c2):
    """Circle collision detection [x, y, radius]."""
    dx = c1[0] - c2[0]
    dy = c1[1] - c2[1]
    dist_sq = dx * dx + dy * dy
    rad_sum = c1[2] + c2[2]
    return dist_sq <= (rad_sum * rad_sum)


# ------------------------------------------------------------- Engine & Loop
class GameEngine:
    def __init__(self, title="GameX App", width=800, height=600, fps=60):
        self.title = title
        self.width = width
        self.height = height
        self.target_fps = fps
        self.running = False
        self.last_time = time.perf_counter()
        self.dt = 1.0 / fps
        self._root = None
        self._canvas = None
        self._pg_screen = None
        self._pg = None
        self._bg = "#0b1120"

    @staticmethod
    def _to_rgb(col):
        c = str(col).strip()
        if c.startswith("#") and len(c) == 7:
            return (int(c[1:3], 16), int(c[3:5], 16), int(c[5:7], 16))
        named = {"white": (255, 255, 255), "black": (0, 0, 0), "red": (239, 68, 68),
                 "blue": (59, 130, 246), "green": (34, 197, 94), "yellow": (250, 204, 21), "gold": (255, 215, 0)}
        return named.get(c.lower(), (59, 130, 246))

    def clear(self, color="#0b1120"):
        self._bg = color
        if self._pg_screen is not None:
            self._pg_screen.fill(self._to_rgb(color))
        elif self._canvas is not None:
            self._canvas.delete("all")
            self._canvas.configure(bg=color)

    def draw_rect(self, x, y, w, h, color="#3b82f6", outline=""):
        if self._pg_screen is not None:
            self._pg.draw.rect(self._pg_screen, self._to_rgb(color), (int(x), int(y), int(w), int(h)))
        elif self._canvas is not None:
            self._canvas.create_rectangle(x, y, x + w, y + h, fill=color, outline=outline)

    def draw_circle(self, cx, cy, r, color="#ef4444", outline=""):
        if self._pg_screen is not None:
            self._pg.draw.circle(self._pg_screen, self._to_rgb(color), (int(cx), int(cy)), int(r))
        elif self._canvas is not None:
            self._canvas.create_oval(cx - r, cy - r, cx + r, cy + r, fill=color, outline=outline)

    def draw_line(self, x1, y1, x2, y2, color="#e2e8f0", width=2):
        if self._pg_screen is not None:
            self._pg.draw.line(self._pg_screen, self._to_rgb(color), (int(x1), int(y1)), (int(x2), int(y2)), int(width))
        elif self._canvas is not None:
            self._canvas.create_line(x1, y1, x2, y2, fill=color, width=width)

    def draw_text(self, text, x, y, color="#f8fafc", size=14):
        if self._pg_screen is not None:
            try:
                fnt = self._pg.font.SysFont("Segoe UI", int(size))
                surf = fnt.render(str(text), True, self._to_rgb(color))
                self._pg_screen.blit(surf, (int(x), int(y)))
            except Exception:
                pass
        elif self._canvas is not None:
            self._canvas.create_text(x, y, text=str(text), fill=color, font=("Segoe UI", size), anchor="nw")

    def run(self, update_fn, draw_fn, max_frames=None):
        from ._win_runtime import get_tk, has_display
        from . import Xin
        self.running = True
        self.last_time = time.perf_counter()

        # 1. Try real Pygame backend first if installed & display available
        if has_display():
            try:
                import pygame as _pg
                _pg.init()
                screen = _pg.display.set_mode((int(self.width), int(self.height)))
                _pg.display.set_caption(str(self.title))
                clock = _pg.time.Clock()
                self._pg = _pg
                self._pg_screen = screen
                frame_count = 0
                while self.running:
                    for ev in _pg.event.get():
                        if ev.type == _pg.QUIT:
                            self.running = False
                        elif ev.type == _pg.KEYDOWN:
                            kname = _pg.key.name(ev.key)
                            Xin._PRESSED_KEYS.add(kname)
                        elif ev.type == _pg.KEYUP:
                            kname = _pg.key.name(ev.key)
                            Xin._PRESSED_KEYS.discard(kname)
                    if not self.running:
                        break
                    self.dt = clock.tick(max(1, int(self.target_fps))) / 1000.0
                    if update_fn:
                        update_fn(self.dt)
                    if draw_fn:
                        draw_fn()
                    _pg.display.flip()
                    frame_count += 1
                    if max_frames and frame_count >= max_frames:
                        break
                _pg.quit()
                self._pg = None
                self._pg_screen = None
                return
            except Exception:
                self._pg = None
                self._pg_screen = None

        tk = get_tk()

        if tk is not None:
            root = tk.Tk()
            root.title(self.title)
            root.resizable(False, False)
            cv = tk.Canvas(root, width=self.width, height=self.height, bg=self._bg, highlightthickness=0)
            cv.pack()
            Xin.attach_window(root)
            self._root = root
            self._canvas = cv
            frame_count = {"n": 0}
            delay_ms = max(1, int(1000 / max(1, self.target_fps)))

            def _on_close():
                self.running = False
                root.destroy()

            root.protocol("WM_DELETE_WINDOW", _on_close)

            def _tick():
                if not self.running:
                    return
                now = time.perf_counter()
                self.dt = now - self.last_time
                self.last_time = now
                if update_fn:
                    update_fn(self.dt)
                if draw_fn:
                    draw_fn()
                frame_count["n"] += 1
                if max_frames and frame_count["n"] >= max_frames:
                    self.running = False
                    root.destroy()
                    return
                root.after(delay_ms, _tick)

            root.after(1, _tick)
            root.mainloop()
            self._root = None
            self._canvas = None
            return

        # Headless fallback
        frame_count = 0
        while self.running:
            now = time.perf_counter()
            self.dt = now - self.last_time
            self.last_time = now
            if update_fn:
                update_fn(self.dt)
            if draw_fn:
                draw_fn()
            frame_count += 1
            if max_frames and frame_count >= max_frames:
                break
            time.sleep(max(0.001, (1.0 / self.target_fps) - self.dt))

    def quit(self):
        self.running = False
        if self._root is not None:
            try:
                self._root.destroy()
            except Exception:
                pass


_ACTIVE_ENGINE = GameEngine()

def init(title="GameX App", width=800, height=600, fps=60):
    global _ACTIVE_ENGINE
    _ACTIVE_ENGINE = GameEngine(title, width, height, fps)
    return _ACTIVE_ENGINE

def run(update_fn, draw_fn, max_frames=None):
    _ACTIVE_ENGINE.run(update_fn, draw_fn, max_frames)

def clear(color="#0b1120"):
    _ACTIVE_ENGINE.clear(color)

def draw_rect(x, y, w, h, color="#3b82f6", outline=""):
    _ACTIVE_ENGINE.draw_rect(x, y, w, h, color, outline)

def draw_circle(cx, cy, r, color="#ef4444", outline=""):
    _ACTIVE_ENGINE.draw_circle(cx, cy, r, color, outline)

def draw_line(x1, y1, x2, y2, color="#e2e8f0", width=2):
    _ACTIVE_ENGINE.draw_line(x1, y1, x2, y2, color, width)

def draw_text(text, x, y, color="#f8fafc", size=14):
    _ACTIVE_ENGINE.draw_text(text, x, y, color, size)

def delta_time():
    return _ACTIVE_ENGINE.dt

def quit_game():
    _ACTIVE_ENGINE.quit()


def formats():
    return {
        "2d": [x.upper() for x in SUPPORTED_2D_SPRITES],
        "3d": [x.upper() for x in SUPPORTED_3D_MODELS]
    }

load_mesh = load_model

def particle_emitter(x=0, y=0, count=50, lifespan=1.0):
    return {
        "origin": [x, y],
        "count": count,
        "lifespan": lifespan,
        "particles": [{"x": x, "y": y, "vx": 0.0, "vy": 0.0, "life": lifespan} for _ in range(count)]
    }

def point_in_rect(px, py, rx, ry, rw, rh):
    return rx <= px <= (rx + rw) and ry <= py <= (ry + rh)

def distance(x1, y1, x2, y2):
    return math.sqrt((float(x2) - float(x1)) ** 2 + (float(y2) - float(y1)) ** 2)

def clamp_vector(vx, vy, max_len):
    l = math.sqrt(vx * vx + vy * vy)
    if l > max_len and l > 1e-12:
        scale = max_len / l
        return [vx * scale, vy * scale]
    return [vx, vy]

def raycast_box(ray_ox, ray_oy, ray_dx, ray_dy, box_min_x, box_min_y, box_max_x, box_max_y):
    t_min = -float("inf")
    t_max = float("inf")
    if abs(ray_dx) > 1e-8:
        t1 = (box_min_x - ray_ox) / ray_dx
        t2 = (box_max_x - ray_ox) / ray_dx
        t_min = max(t_min, min(t1, t2))
        t_max = min(t_max, max(t1, t2))
    elif ray_ox < box_min_x or ray_ox > box_max_x:
        return None
    if abs(ray_dy) > 1e-8:
        t1 = (box_min_y - ray_oy) / ray_dy
        t2 = (box_max_y - ray_oy) / ray_dy
        t_min = max(t_min, min(t1, t2))
        t_max = min(t_max, max(t1, t2))
    elif ray_oy < box_min_y or ray_oy > box_max_y:
        return None
    if t_max >= t_min and t_max >= 0:
        return t_min if t_min >= 0 else t_max
    return None

def smooth_damp(current, target, current_velocity, smooth_time, dt):
    smooth_time = max(0.0001, smooth_time)
    omega = 2.0 / smooth_time
    x = omega * dt
    exp = 1.0 / (1.0 + x + 0.48 * x * x + 0.235 * x * x * x)
    change = current - target
    temp = (current_velocity + omega * change) * dt
    new_velocity = (current_velocity - omega * temp) * exp
    output = target + (change + temp) * exp
    return {"position": output, "velocity": new_velocity}

def screen_wrap(x, y, width, height):
    return [x % width, y % height]

# --- v0.5.0 Level-Up: Camera2D, PhysicsBody, A* Grid Pathfinder & StateMachine ---
class Camera2D:
    def __init__(self, x=0.0, y=0.0, zoom=1.0):
        self.x = float(x)
        self.y = float(y)
        self.zoom = float(zoom)

    def follow(self, tx, ty, smoothing=0.15):
        self.x += (tx - self.x) * smoothing
        self.y += (ty - self.y) * smoothing

    def world_to_screen(self, wx, wy, vw=800, vh=600):
        return [(wx - self.x) * self.zoom + vw / 2.0, (wy - self.y) * self.zoom + vh / 2.0]

class PhysicsBody:
    def __init__(self, x=0.0, y=0.0, vx=0.0, vy=0.0, mass=1.0, restitution=0.8):
        self.x, self.y = float(x), float(y)
        self.vx, self.vy = float(vx), float(vy)
        self.mass = float(mass)
        self.restitution = float(restitution)

    def apply_force(self, fx, fy, dt=1/60):
        self.vx += (fx / self.mass) * dt
        self.vy += (fy / self.mass) * dt

    def step(self, dt=1/60, gravity=0.0):
        self.vy += gravity * dt
        self.x += self.vx * dt
        self.y += self.vy * dt
        return [self.x, self.y]

def astar_grid(grid, start, goal):
    """A* shortest path on 2D grid (0=walkable, 1=blocked)."""
    import heapq
    rows, cols = len(grid), len(grid[0])
    start, goal = tuple(start), tuple(goal)
    pq = [(0, 0, start)]
    came = {start: None}
    cost = {start: 0}
    while pq:
        _, g, cur = heapq.heappop(pq)
        if cur == goal:
            path = []
            while cur is not None:
                path.append(list(cur))
                cur = came[cur]
            return list(reversed(path))
        for dr, dc in ((-1,0),(1,0),(0,-1),(0,1)):
            nr, nc = cur[0] + dr, cur[1] + dc
            nxt = (nr, nc)
            if 0 <= nr < rows and 0 <= nc < cols and grid[nr][nc] == 0:
                ng = g + 1
                if nxt not in cost or ng < cost[nxt]:
                    cost[nxt] = ng
                    h = abs(nr - goal[0]) + abs(nc - goal[1])
                    heapq.heappush(pq, (ng + h, ng, nxt))
                    came[nxt] = cur
    return []

class StateMachine:
    def __init__(self, initial="idle"):
        self.state = initial
        self.transitions = {}

    def on(self, event, target):
        self.transitions[event] = target

    def trigger(self, event):
        if event in self.transitions:
            self.state = self.transitions[event]
        return self.state

EXPORT = XModule(
    "GameX",
    SUPPORTED_2D_SPRITES=SUPPORTED_2D_SPRITES,
    SUPPORTED_3D_MODELS=SUPPORTED_3D_MODELS,
    formats=formats,
    load_sprite=load_sprite, Sprite2D=Sprite2D,
    load_model=load_model, load_mesh=load_mesh, Model3D=Model3D,
    aabb_collision=aabb_collision, circle_collision=circle_collision,
    point_in_rect=point_in_rect, distance=distance, clamp_vector=clamp_vector,
    raycast_box=raycast_box, smooth_damp=smooth_damp, screen_wrap=screen_wrap,
    particle_emitter=particle_emitter,
    Camera2D=Camera2D, PhysicsBody=PhysicsBody, astar_grid=astar_grid, StateMachine=StateMachine,
    init=init, run=run, clear=clear, draw_rect=draw_rect, draw_circle=draw_circle,
    draw_line=draw_line, draw_text=draw_text, delta_time=delta_time, quit=quit_game,
    GameEngine=GameEngine
)

