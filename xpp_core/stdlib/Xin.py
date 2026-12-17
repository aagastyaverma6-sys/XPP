"""
Xin - Keyboard & Mouse Input Detection for X++
Provides key event polling, single character capture, mouse coordinate tracking,
and asynchronous event listeners.
"""

import sys
import os
from . import XModule

class InputState:
    def __init__(self):
        self.mouse_x = 0
        self.mouse_y = 0
        self.mouse_buttons = [False, False, False]
        self.pressed_keys = set()
        self.event_handlers = {}

_STATE = InputState()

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
    return key.lower() in _STATE.pressed_keys

class MousePos(dict):
    def __init__(self, x, y):
        super().__init__(x=x, y=y)
        self.x = x
        self.y = y
    def __getitem__(self, item):
        if item in (0, "0"): return self.x
        if item in (1, "1"): return self.y
        return super().__getitem__(item)


def get_mouse_position():
    return MousePos(_STATE.mouse_x, _STATE.mouse_y)

def is_mouse_down(button: int = 0) -> bool:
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
    """Simulates pressing or releasing a key in the event state."""
    if pressed:
        _STATE.pressed_keys.add(key.lower())
        emit("key_down", key)
    else:
        _STATE.pressed_keys.discard(key.lower())
        emit("key_up", key)

def simulate_mouse_click(x: int, y: int, button: int = 0):
    """Simulates mouse click at coordinates."""
    _STATE.mouse_x = x
    _STATE.mouse_y = y
    if 0 <= button < len(_STATE.mouse_buttons):
        _STATE.mouse_buttons[button] = True
        emit("click", x, y, button)
        _STATE.mouse_buttons[button] = False

def get_cursor_pos():
    """Returns (x, y) tuple of current mouse cursor."""
    return (_STATE.mouse_x, _STATE.mouse_y)

# --- v0.5.0 Level-Up: HotkeyManager & MacroRecorder ---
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
    getch=getch, get_key=get_key, is_key_pressed=is_key_pressed, poll_keys=poll_keys,
    get_mouse_position=get_mouse_position, is_mouse_down=is_mouse_down, map_input=map_input,
    on=on, emit=emit, wait_for_key=wait_for_key, is_caps_lock=is_caps_lock,
    simulate_key=simulate_key, simulate_mouse_click=simulate_mouse_click, get_cursor_pos=get_cursor_pos,
    HotkeyManager=HotkeyManager, MacroRecorder=MacroRecorder
)

