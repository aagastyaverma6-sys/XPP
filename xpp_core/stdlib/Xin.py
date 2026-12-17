"""
Xin - Real Keyboard & Mouse Input Detection for X++ (v0.5.0)
Supports OS-level key/cursor polling, non-blocking kbhit(), tkinter window
event attachment (attach_window), hotkeys, and macro recording.
"""

import os
import sys
from . import XModule


class InputState:
    def __init__(self):
        self.mouse_x = 0
        self.mouse_y = 0
        self.mouse_buttons = [False, False, False]
        self.pressed_keys = set()
        self.event_handlers = {}


_STATE = InputState()


def kbhit() -> bool:
    """Non-blocking check if a key is waiting in stdin."""
    if os.name == "nt":
        try:
            import msvcrt
            return bool(msvcrt.kbhit())
        except Exception:
            return False
    try:
        import select
        r, _, _ = select.select([sys.stdin], [], [], 0)
        return bool(r)
    except Exception:
        return False


def getch():
    """Reads a single keypress without waiting for Enter."""
    if os.name == "nt":
        import msvcrt
        return msvcrt.getch().decode("utf-8", errors="ignore")
    else:
        import tty, termios
        fd = sys.stdin.fileno()
        try:
            old_settings = termios.tcgetattr(fd)
            try:
                tty.setraw(sys.stdin.fileno())
                ch = sys.stdin.read(1)
            finally:
                termios.tcsetattr(fd, termios.TCSADRAIN, old_settings)
            return ch
        except Exception:
            return sys.stdin.read(1) if not sys.stdin.isatty() else ""


def get_key():
    return getch()


def is_key_pressed(key: str) -> bool:
    k = key.lower()
    if k in _STATE.pressed_keys:
        return True
    if os.name == "nt" and len(k) == 1:
        try:
            import ctypes
            vk = ord(k.upper())
            return (ctypes.windll.user32.GetAsyncKeyState(vk) & 0x8000) != 0
        except Exception:
            pass
    return False


class MousePos(dict):
    def __init__(self, x, y):
        super().__init__(x=x, y=y)
        self.x = x
        self.y = y

    def __getitem__(self, item):
        if item in (0, "0"):
            return self.x
        if item in (1, "1"):
            return self.y
        return super().__getitem__(item)


def get_mouse_position():
    if os.name == "nt":
        try:
            import ctypes
            class POINT(ctypes.Structure):
                _fields_ = [("x", ctypes.c_long), ("y", ctypes.c_long)]
            pt = POINT()
            if ctypes.windll.user32.GetCursorPos(ctypes.byref(pt)):
                _STATE.mouse_x, _STATE.mouse_y = pt.x, pt.y
        except Exception:
            pass
    return MousePos(_STATE.mouse_x, _STATE.mouse_y)


def is_mouse_down(button: int = 0) -> bool:
    if os.name == "nt" and button in (0, 1, 2):
        try:
            import ctypes
            vk = {0: 0x01, 1: 0x02, 2: 0x04}[button]
            if (ctypes.windll.user32.GetAsyncKeyState(vk) & 0x8000) != 0:
                return True
        except Exception:
            pass
    if 0 <= button < len(_STATE.mouse_buttons):
        return _STATE.mouse_buttons[button]
    return False


def poll_keys():
    return list(_STATE.pressed_keys)


def map_input(key, action):
    return {"key": key, "action": action}


def on(event_name: str, handler):
    _STATE.event_handlers.setdefault(event_name, []).append(handler)


def emit(event_name: str, *args):
    for h in _STATE.event_handlers.get(event_name, []):
        h(*args)


def attach_window(tk_widget):
    """Attach live tkinter KeyPress/KeyRelease/Motion/Button events to Xin state."""
    def _kd(e):
        k = (e.keysym or e.char or "").lower()
        if k:
            _STATE.pressed_keys.add(k)
            emit("key_down", k)

    def _ku(e):
        k = (e.keysym or e.char or "").lower()
        if k:
            _STATE.pressed_keys.discard(k)
            emit("key_up", k)

    def _mv(e):
        _STATE.mouse_x, _STATE.mouse_y = e.x, e.y
        emit("mouse_move", e.x, e.y)

    def _bd(e):
        idx = max(0, min(2, e.num - 1))
        _STATE.mouse_x, _STATE.mouse_y = e.x, e.y
        _STATE.mouse_buttons[idx] = True
        emit("click", e.x, e.y, idx)

    def _bu(e):
        idx = max(0, min(2, e.num - 1))
        _STATE.mouse_buttons[idx] = False

    tk_widget.bind("<KeyPress>", _kd)
    tk_widget.bind("<KeyRelease>", _ku)
    tk_widget.bind("<Motion>", _mv)
    tk_widget.bind("<ButtonPress>", _bd)
    tk_widget.bind("<ButtonRelease>", _bu)
    return tk_widget


def wait_for_key(expected=None):
    """Blocks until a key (or specific key) is pressed."""
    while True:
        k = getch()
        if expected is None or k.lower() == expected.lower():
            return k


def is_caps_lock() -> bool:
    """Checks if Caps Lock is currently active."""
    if os.name == "nt":
        import ctypes
        return (ctypes.windll.user32.GetKeyState(0x14) & 1) != 0
    return False


def simulate_key(key: str, pressed: bool = True):
    if pressed:
        _STATE.pressed_keys.add(key.lower())
        emit("key_down", key)
    else:
        _STATE.pressed_keys.discard(key.lower())
        emit("key_up", key)


def simulate_mouse_click(x: int, y: int, button: int = 0):
    _STATE.mouse_x = x
    _STATE.mouse_y = y
    if 0 <= button < len(_STATE.mouse_buttons):
        _STATE.mouse_buttons[button] = True
        emit("click", x, y, button)
        _STATE.mouse_buttons[button] = False


def get_cursor_pos():
    p = get_mouse_position()
    return (p.x, p.y)


class HotkeyManager:
    def __init__(self):
        self.bindings = {}

    def register(self, combo: str, callback):
        self.bindings[combo.lower()] = callback

    def trigger(self, combo: str, *args, **kwargs):
        cb = self.bindings.get(combo.lower())
        return cb(*args, **kwargs) if cb else None


class MacroRecorder:
    def __init__(self):
        self.events = []
        self.recording = False

    def start(self):
        self.events.clear()
        self.recording = True

    def stop(self):
        self.recording = False
        return list(self.events)

    def record(self, kind, *args):
        if self.recording:
            self.events.append((kind, args))

    def replay(self):
        for kind, args in self.events:
            if kind == "key":
                simulate_key(*args)
            elif kind == "click":
                simulate_mouse_click(*args)


EXPORT = XModule(
    "Xin",
    kbhit=kbhit, getch=getch, get_key=get_key, is_key_pressed=is_key_pressed, poll_keys=poll_keys,
    get_mouse_position=get_mouse_position, is_mouse_down=is_mouse_down, map_input=map_input,
    on=on, emit=emit, attach_window=attach_window, wait_for_key=wait_for_key, is_caps_lock=is_caps_lock,
    simulate_key=simulate_key, simulate_mouse_click=simulate_mouse_click, get_cursor_pos=get_cursor_pos,
    HotkeyManager=HotkeyManager, MacroRecorder=MacroRecorder,
)
