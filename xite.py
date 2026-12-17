#!/usr/bin/env python3
"""
Xite IDE v0.4.9 – Next-Gen Modern Code Editor for X++
Features:
- Cupertino dark glassmorphism aesthetic
- Multi-tab editor with unsaved indicators and breadcrumbs
- Activity Bar (Explorer, Search, Git, Diagnostics, XPM, AI Assist, Settings)
- Built-in fully functional interactive Terminal with ANSI color rendering (pty on Unix, pipe fallback)
- Real-time IntelliSense / Autocomplete popup for X++ keywords, stdlibs, and local symbols
- Rust/Clang-grade diagnostic pointers & Problems panel
- One-click formatting (x fmt), linter (x check), test runner (x test), and multi-engine runner (ZITR/ZCOM/ZJIT/XITR/XCOM/ITR/AI)
- Global workspace search with regex & jump-to-match
- Command Palette (Ctrl+Shift+P / F1)

Author: Aagastya Verma / Atom Software
"""

import os
import sys
import re
import time
import queue
import shutil
import signal
import threading
import subprocess
from datetime import datetime

# Check if GUI is available
TK_AVAILABLE = True
try:
    import tkinter as tk
    from tkinter import ttk, filedialog, messagebox, font as tkfont
except (ImportError, ModuleNotFoundError):
    TK_AVAILABLE = False

APP_DIR = os.path.dirname(os.path.abspath(__file__))
REPO_ROOT = APP_DIR

# ----------------- Cupertino Glassmorphism Palette -----------------
THEME = {
    "bg_root":       "#0d0f18",
    "bg_titlebar":   "#131524",
    "bg_activity":   "#0b0c14",
    "bg_sidebar":    "#111320",
    "bg_editor":     "#151726",
    "bg_gutter":     "#111320",
    "bg_tabs":       "#0e101b",
    "bg_tab_active": "#151726",
    "bg_tab_hover":  "#1b1e32",
    "bg_panel":      "#0d0f18",
    "bg_terminal":   "#090a10",
    "bg_status":     "#090a10",
    "bg_input":      "#1a1d30",
    "bg_selection":  "#2b3054",
    "bg_hover":      "#20243a",
    "bg_card":       "#171a2c",
    "border":        "#242842",
    "border_subtle": "#1a1d30",
    "text_main":     "#e2e8f0",
    "text_muted":    "#78829d",
    "text_dim":      "#47516e",
    "text_bright":   "#ffffff",
    # Accent colors
    "accent":        "#818cf8",   # Electric Indigo
    "accent_hover":  "#949eff",
    "accent_active": "#6366f1",
    "accent2":       "#c084fc",   # Neon Violet
    "accent3":       "#38bdf8",   # Sky Cyan
    "success":       "#34d399",   # Emerald
    "warning":       "#fbbf24",   # Amber
    "error":         "#f87171",   # Coral Red
    # Syntax tokens
    "syn_keyword":   "#c084fc",
    "syn_control":   "#f472b6",
    "syn_fn":        "#38bdf8",
    "syn_string":    "#4ade80",
    "syn_number":    "#fb923c",
    "syn_comment":   "#64748b",
    "syn_directive": "#818cf8",
    "syn_builtin":   "#22d3ee",
    "syn_module":    "#a78bfa",
    "syn_operator":  "#94a3b8",
}

# Terminal ANSI 16 Color Mapping
ANSI_COLORS = {
    "30": "#1e293b", "31": "#f87171", "32": "#4ade80", "33": "#facc15",
    "34": "#60a5fa", "35": "#c084fc", "36": "#38bdf8", "37": "#f1f5f9",
    "90": "#64748b", "91": "#ef4444", "92": "#22c55e", "93": "#eab308",
    "94": "#3b82f6", "95": "#a855f7", "96": "#06b6d4", "97": "#ffffff",
}

XPP_KEYWORDS = [
    "fn", "end", "if", "elif", "else", "while", "loop", "from", "to", "step",
    "in", "safe", "fail", "return", "break", "continue", "out", "push",
    "and", "or", "not", "true", "false", "nil", "len", "read", "write", "use", "import"
]

XPP_BUILTINS = [
    "print", "input", "range", "len", "int", "float", "str", "abs", "min", "max",
    "sum", "sorted", "open", "type", "clock", "contains", "keys", "values", "get", "set"
]

XPP_MODULES = [
    "mathX", "Xsci", "Xnum", "Xlin", "XCAS", "XCalculus", "Xplotlib",
    "ScrapeX", "XWeb", "XWview", "GraphiX", "XGUI", "TerminX", "Xin",
    "GameX", "Xanmin8", "os", "sys", "pathlib", "shutil", "time", "datetime",
    "random", "json", "csv", "re", "collections", "itertools", "functools",
    "urllib", "http", "socket", "unittest", "logging", "sqlite3"
]

MODULE_MEMBERS = {
    "mathX": ["sqrt", "cbrt", "pow", "exp", "log", "log2", "log10", "sin", "cos", "tan", "asin", "acos", "atan", "atan2", "deg2rad", "rad2deg", "hypot", "factorial", "gcd", "lcm", "is_prime", "primes_up_to", "prime_factors", "next_prime", "fib", "sigmoid", "relu", "softmax", "percentile", "mean", "median", "variance", "stdev", "pi", "e", "tau", "phi", "inf"],
    "Xnum": ["array", "zeros", "ones", "full", "eye", "identity", "arange", "linspace", "logspace", "random", "reshape", "transpose", "dot", "matmul", "norm", "cross", "sum", "mean", "std", "min", "max", "clip", "cumsum", "diff", "argmax", "argmin", "sort", "argsort", "unique", "diag", "outer", "concatenate", "stack", "where", "nonzero", "all_close"],
    "Xlin": ["dot", "norm", "normalize", "cross", "angle", "proj", "transpose", "trace", "det", "inv", "solve", "lu", "qr", "eig", "eigenvalues", "cholesky", "rank", "matrix_power", "outer", "gram_schmidt", "frobenius_norm", "condition_number", "least_squares", "identity"],
    "Xsci": ["minimize", "root", "bisection", "secant", "curve_fit", "quad", "trapz", "simpson", "rk4", "integrate_ode", "interp1d", "fft", "ifft", "convolve", "filter_lowpass", "moving_average", "standardize", "minmax_scale", "norm_pdf", "norm_cdf", "poisson_pmf", "euclidean_distance", "cosine_similarity"],
    "ScrapeX": ["fetch", "get", "post", "parse", "select", "select_one", "text", "attr", "attrs", "extract_links", "extract_tables", "extract_table", "extract_images", "extract_meta_tags", "extract_headings", "extract_forms", "strip_tags", "clean_text", "extract_emails", "extract_urls"],
    "TerminX": ["colorize", "red", "green", "yellow", "blue", "magenta", "cyan", "bold", "italic", "underline", "clear", "move_cursor", "get_terminal_size", "box", "table", "progress_bar", "prompt", "banner", "hr", "spinner", "key_value", "badge"],
    "GameX": ["init", "run", "delta_time", "quit", "load_sprite", "Sprite2D", "load_model", "Model3D", "aabb_collision", "circle_collision", "point_in_rect", "distance", "clamp_vector", "raycast_box", "smooth_damp", "screen_wrap", "particle_emitter"],
    "XWeb": ["page", "card", "dashboard", "button", "input_tag", "div", "p", "span", "a", "h1", "h2", "h3", "h4", "section", "nav", "header", "footer", "ul", "ol", "img", "style", "stylesheet", "table", "form", "badge", "alert", "modal", "navbar", "grid", "sanitize_html", "json_response", "app"],
    "GraphiX": ["create_canvas", "clear", "rect", "circle", "line", "polygon", "text", "path", "ellipse", "rounded_rect", "bezier_curve", "star", "grid", "apply_css", "to_svg", "show", "save_svg"],
    "XCAS": ["expr", "diff", "integrate", "simplify", "expand", "subst", "substitute", "eval", "solve", "solve_linear", "factor", "degree", "taylor_series", "to_string"],
    "XCalculus": ["limit", "derivative", "partial_derivative", "jacobian", "hessian", "integrate", "integrate_trapezoid", "integrate_simpson", "double_integral", "triple_integral", "gradient", "divergence", "curl", "laplacian", "directional_derivative", "tangent_line", "normal_line", "critical_points_1d", "arc_length", "surface_area_revolution", "monte_carlo_integral"],
    "Xanmin8": ["Circle", "Square", "Line", "Text", "MathTex", "Rectangle", "Dot", "Arrow", "Polygon", "Animation", "Create", "FadeIn", "FadeOut", "Transform", "RotateAnimation", "ScaleAnimation", "ShiftAnimation", "ease_in_out", "ease_out_bounce", "Scene", "render_svg"],
    "Xin": ["getch", "get_key", "is_key_pressed", "poll_keys", "get_mouse_position", "is_mouse_down", "map_input", "on", "emit", "wait_for_key", "is_caps_lock", "simulate_key", "simulate_mouse_click", "get_cursor_pos"],
    "Xplotlib": ["figure", "plot", "scatter", "bar", "hist", "plot3d", "scatter3d", "surface3d", "animate", "title", "xlabel", "ylabel", "zlabel", "grid", "render_ascii", "render_svg", "show", "savefig", "plot_2d", "plot_3d", "plot_4d_animated", "pie", "step_plot", "area_plot", "box_plot", "heatmap", "errorbar"],
    "XGUI": ["window", "card", "button", "text_input", "input_field", "slider", "row", "col", "render_html", "checkbox", "switch", "select", "textarea", "progress", "badge"],
}



if TK_AVAILABLE:
    # ----------------- Interactive Terminal Subsystem -----------------
    class InteractiveTerminal(tk.Frame):
        """
        Fully Functional Interactive Terminal (VS Code equivalent).
        Uses Unix pseudo-terminal (PTY) when available, with bidirectional character/line streaming,
        ANSI escape color rendering, Ctrl+C interrupt, carriage return updates, and shell commands.
        """
        def __init__(self, master, working_dir=None, **kwargs):
            super().__init__(master, bg=THEME["bg_terminal"], **kwargs)
            self.working_dir = working_dir or REPO_ROOT
            self.pty_master = None
            self.proc = None
            self.running = False
            self.out_queue = queue.Queue()
            self._history = []
            self._hist_idx = 0

            self._build_ui()
            self._start_shell()

        def _build_ui(self):
            # Terminal toolbar
            tb = tk.Frame(self, bg=THEME["bg_titlebar"], height=28)
            tb.pack(side="top", fill="x")
            tb.pack_propagate(False)

            tk.Label(tb, text="  TERMINAL", bg=THEME["bg_titlebar"], fg=THEME["text_muted"],
                     font=("Segoe UI Semibold", 8)).pack(side="left")

            self.shell_lbl = tk.Label(tb, text="[bash]", bg=THEME["bg_titlebar"], fg=THEME["accent3"],
                                      font=("Segoe UI", 8))
            self.shell_lbl.pack(side="left", padx=6)

            # Actions right
            def tbtn(txt, cmd):
                b = tk.Button(tb, text=txt, command=cmd, bg=THEME["bg_titlebar"], fg=THEME["text_muted"],
                              activebackground=THEME["bg_hover"], activeforeground="#ffffff",
                              bd=0, padx=6, pady=2, font=("Segoe UI", 8), cursor="hand2")
                b.pack(side="right", padx=2)
                return b

            tbtn("Kill 🗑", self.restart_shell)
            tbtn("Clear 🧹", self.clear_terminal)
            tbtn("REPL ⚡", self._launch_repl)
            tbtn("Run X++ ▶", self._quick_run_xpp)

            # Text Widget with scrollbar
            text_frame = tk.Frame(self, bg=THEME["bg_terminal"])
            text_frame.pack(side="bottom", fill="both", expand=True)

            # Choose font
            term_font = ("Consolas", 10)
            for f in ("Cascadia Code", "JetBrains Mono", "Consolas", "Courier New"):
                if f in tkfont.families():
                    term_font = (f, 10)
                    break

            self.text = tk.Text(
                text_frame,
                bg=THEME["bg_terminal"],
                fg=THEME["text_main"],
                insertbackground=THEME["accent3"],
                selectbackground=THEME["bg_selection"],
                selectforeground="#ffffff",
                font=term_font,
                relief="flat",
                bd=0,
                padx=10,
                pady=8,
                wrap="char",
                undo=False
            )
            vsb = ttk.Scrollbar(text_frame, orient="vertical", command=self.text.yview)
            self.text.configure(yscrollcommand=vsb.set)
            vsb.pack(side="right", fill="y")
            self.text.pack(side="left", fill="both", expand=True)

            # Setup ANSI tags
            for code, col in ANSI_COLORS.items():
                self.text.tag_configure(f"ansi_{code}", foreground=col)
            self.text.tag_configure("ansi_bold", font=(term_font[0], term_font[1], "bold"))
            self.text.tag_configure("ansi_underline", underline=True)
            self.text.tag_configure("term_prompt", foreground=THEME["accent3"], font=(term_font[0], term_font[1], "bold"))
            self.text.tag_configure("term_err", foreground=THEME["error"])
            self.text.tag_configure("term_ok", foreground=THEME["success"])

            # Full Interactive Keystrokes (VS Code Grade)
            self.text.bind("<KeyPress>", self._on_key)
            self.text.bind("<Return>", self._on_return)
            self.text.bind("<BackSpace>", self._on_backspace)
            self.text.bind("<Tab>", self._on_tab)
            self.text.bind("<Control-c>", self._on_ctrl_c)
            self.text.bind("<Control-d>", self._on_ctrl_d)
            self.text.bind("<Control-l>", self._on_ctrl_l)
            self.text.bind("<Up>", self._on_history_up)
            self.text.bind("<Down>", self._on_history_down)
            self.text.bind("<Left>", self._on_left)
            self.text.bind("<Right>", self._on_right)
            self.text.bind("<Home>", self._on_home)
            self.text.bind("<End>", self._on_end)
            self.text.bind("<Delete>", self._on_delete)
            self.text.bind("<Configure>", self._on_resize)

            self.input_start_idx = "1.0"
            self.after(50, self._pump_output)

        def _start_shell(self):
            # Select shell
            if os.name == "nt":
                shell_cmd = ["cmd.exe"]
                self.shell_lbl.configure(text="[cmd.exe]")
            else:
                shell = os.environ.get("SHELL", "/bin/bash")
                if not os.path.exists(shell):
                    shell = "/bin/sh"
                shell_cmd = [shell]
                self.shell_lbl.configure(text=f"[{os.path.basename(shell)}]")

            env = os.environ.copy()
            env["TERM"] = "xterm-256color"
            env["PYTHONPATH"] = REPO_ROOT + os.pathsep + env.get("PYTHONPATH", "")

            try:
                # Use pty on Unix if available
                if hasattr(os, "openpty") and os.name != "nt":
                    master, slave = os.openpty()
                    self.pty_master = master
                    self.proc = subprocess.Popen(
                        shell_cmd,
                        stdin=slave,
                        stdout=slave,
                        stderr=slave,
                        cwd=self.working_dir,
                        env=env,
                        preexec_fn=os.setsid,
                        close_fds=True
                    )
                    os.close(slave)
                    self.running = True
                    threading.Thread(target=self._read_pty, daemon=True).start()
                else:
                    self.proc = subprocess.Popen(
                        shell_cmd,
                        stdin=subprocess.PIPE,
                        stdout=subprocess.PIPE,
                        stderr=subprocess.PIPE,
                        cwd=self.working_dir,
                        env=env,
                        text=False,
                        bufsize=0
                    )
                    self.running = True
                    threading.Thread(target=self._read_pipe, args=(self.proc.stdout,), daemon=True).start()
                    threading.Thread(target=self._read_pipe, args=(self.proc.stderr,), daemon=True).start()
            except Exception as e:
                self._insert_text(f"[Terminal Error] Could not start shell: {e}\n", "term_err")

        def _read_pty(self):
            import select
            while self.running and self.pty_master is not None:
                try:
                    r, _, _ = select.select([self.pty_master], [], [], 0.05)
                    if r:
                        data = os.read(self.pty_master, 4096)
                        if not data:
                            break
                        self.out_queue.put(data.decode("utf-8", errors="replace"))
                except Exception:
                    break

        def _read_pipe(self, stream):
            while self.running and stream:
                try:
                    chunk = stream.read(512)
                    if not chunk: break
                    self.out_queue.put(chunk.decode("utf-8", errors="replace"))
                except Exception:
                    break

        def _pump_output(self):
            try:
                while True:
                    data = self.out_queue.get_nowait()
                    self._render_ansi(data)
            except queue.Empty:
                pass
            if self.running or not self.out_queue.empty():
                self.after(30, self._pump_output)

        def _render_ansi(self, text):
            # Parse ANSI escape sequences and render with tags
            ansi_regex = re.compile(r'\x1b\[([0-9;]*)([A-Za-z])')
            idx = 0
            current_tags = []

            for m in ansi_regex.finditer(text):
                # Text before escape
                chunk = text[idx:m.start()]
                if chunk:
                    self._insert_chunk(chunk, current_tags)
                codes = m.group(1).split(";")
                cmd = m.group(2)
                if cmd == "m":
                    for c in codes:
                        if c in ("0", ""):
                            current_tags = []
                        elif c == "1":
                            current_tags.append("ansi_bold")
                        elif c == "4":
                            current_tags.append("ansi_underline")
                        elif c in ANSI_COLORS:
                            current_tags = [t for t in current_tags if not t.startswith("ansi_3") and not t.startswith("ansi_9")]
                            current_tags.append(f"ansi_{c}")
                elif cmd == "K":
                    pass # clear line
                elif cmd in ("H", "f"):
                    pass # move cursor
                idx = m.end()

            rem = text[idx:]
            if rem:
                self._insert_chunk(rem, current_tags)

            self.text.see("end")
            self.input_start_idx = self.text.index("end-1c")

        def _insert_chunk(self, chunk, tags):
            # Handle carriage returns
            if "\r" in chunk and "\n" not in chunk:
                # overwrite current line
                line_start = self.text.index("insert linestart")
                self.text.delete(line_start, "insert")
                chunk = chunk.replace("\r", "")
            self.text.insert("end", chunk, tuple(tags))

        def _insert_text(self, text, tag=None):
            if tag:
                self.text.insert("end", text, tag)
            else:
                self.text.insert("end", text)
            self.text.see("end")
            self.input_start_idx = self.text.index("end-1c")

        def _on_key(self, event):
            # Intercept character input and write to pty or pipe
            if event.char and event.keysym not in ("Return", "BackSpace", "Up", "Down", "Left", "Right", "Tab", "Home", "End", "Delete"):
                if self.pty_master is not None:
                    try:
                        os.write(self.pty_master, event.char.encode("utf-8"))
                        return "break"
                    except Exception:
                        pass

        def _on_return(self, event):
            if self.pty_master is not None:
                try:
                    os.write(self.pty_master, b"\n")
                    return "break"
                except Exception:
                    pass
            else:
                # Pipe fallback
                user_input = self.text.get(self.input_start_idx, "end-1c")
                self.text.insert("end", "\n")
                if user_input.strip():
                    self._history.append(user_input)
                    self._hist_idx = len(self._history)
                if self.proc and self.proc.stdin:
                    try:
                        self.proc.stdin.write((user_input + "\n").encode("utf-8"))
                        self.proc.stdin.flush()
                    except Exception as e:
                        self._insert_text(f"\n[Write Error]: {e}\n", "term_err")
                return "break"

        def _on_backspace(self, event):
            if self.pty_master is not None:
                try:
                    os.write(self.pty_master, b"\x7f")
                    return "break"
                except Exception:
                    pass
            else:
                if self.text.compare("insert", "<=", self.input_start_idx):
                    return "break"

        def _on_tab(self, event):
            if self.pty_master is not None:
                try:
                    os.write(self.pty_master, b"\t")
                    return "break"
                except Exception:
                    pass
            return "break"

        def _on_ctrl_c(self, event):
            if self.pty_master is not None and self.proc:
                try:
                    os.killpg(os.getpgid(self.proc.pid), signal.SIGINT)
                except Exception:
                    pass
                return "break"
            elif self.proc:
                try:
                    self.proc.send_signal(signal.SIGINT)
                except Exception:
                    pass
                return "break"

        def _on_ctrl_d(self, event):
            if self.pty_master is not None:
                try:
                    os.write(self.pty_master, b"\x04")
                    return "break"
                except Exception:
                    pass
            return "break"

        def _on_ctrl_l(self, event):
            self.clear_terminal()
            if self.pty_master is not None:
                try:
                    os.write(self.pty_master, b"\x0c")
                except Exception:
                    pass
            return "break"

        def _on_history_up(self, event):
            if self.pty_master is not None:
                try:
                    os.write(self.pty_master, b"\x1b[A")
                    return "break"
                except Exception:
                    pass
            if self._history and self._hist_idx > 0:
                self._hist_idx -= 1
                cmd = self._history[self._hist_idx]
                self.text.delete(self.input_start_idx, "end")
                self.text.insert(self.input_start_idx, cmd)
            return "break"

        def _on_history_down(self, event):
            if self.pty_master is not None:
                try:
                    os.write(self.pty_master, b"\x1b[B")
                    return "break"
                except Exception:
                    pass
            if self._history and self._hist_idx < len(self._history) - 1:
                self._hist_idx += 1
                cmd = self._history[self._hist_idx]
                self.text.delete(self.input_start_idx, "end")
                self.text.insert(self.input_start_idx, cmd)
            elif self._hist_idx >= len(self._history) - 1:
                self._hist_idx = len(self._history)
                self.text.delete(self.input_start_idx, "end")
            return "break"

        def _on_left(self, event):
            if self.pty_master is not None:
                try:
                    os.write(self.pty_master, b"\x1b[D")
                    return "break"
                except Exception:
                    pass
            return "break"

        def _on_right(self, event):
            if self.pty_master is not None:
                try:
                    os.write(self.pty_master, b"\x1b[C")
                    return "break"
                except Exception:
                    pass
            return "break"

        def _on_home(self, event):
            if self.pty_master is not None:
                try:
                    os.write(self.pty_master, b"\x1b[H")
                    return "break"
                except Exception:
                    pass
            return "break"

        def _on_end(self, event):
            if self.pty_master is not None:
                try:
                    os.write(self.pty_master, b"\x1b[F")
                    return "break"
                except Exception:
                    pass
            return "break"

        def _on_delete(self, event):
            if self.pty_master is not None:
                try:
                    os.write(self.pty_master, b"\x1b[3~")
                    return "break"
                except Exception:
                    pass
            return "break"

        def _on_resize(self, event):
            if self.pty_master is not None:
                try:
                    import fcntl, termios, struct
                    cols = max(20, event.width // 8)
                    rows = max(5, event.height // 16)
                    winsize = struct.pack("HHHH", rows, cols, 0, 0)
                    fcntl.ioctl(self.pty_master, termios.TIOCSWINSZ, winsize)
                except Exception:
                    pass

        def _launch_repl(self):
            self.send_command(f"{sys.executable} -m xpp_core.cli repl\n")

        def send_command(self, cmd_str):
            """Executes a command directly in the terminal."""
            if not cmd_str.endswith("\n"):
                cmd_str += "\n"
            if self.pty_master is not None:
                try:
                    os.write(self.pty_master, cmd_str.encode("utf-8"))
                except Exception:
                    pass
            elif self.proc and self.proc.stdin:
                try:
                    self.proc.stdin.write(cmd_str.encode("utf-8"))
                    self.proc.stdin.flush()
                except Exception:
                    pass

        def clear_terminal(self):
            self.text.delete("1.0", "end")
            self.input_start_idx = "1.0"

        def restart_shell(self):
            self.running = False
            if self.proc:
                try:
                    self.proc.terminate()
                except Exception:
                    pass
            if self.pty_master:
                try:
                    os.close(self.pty_master)
                except Exception:
                    pass
            self.pty_master = None
            self.proc = None
            self.clear_terminal()
            self._start_shell()
            self.after(50, self._pump_output)

        def _quick_run_xpp(self):
            self.send_command(f"{sys.executable} -m xpp_core.cli version\n")


    # ----------------- IntelliSense / Autocomplete Popup -----------------
    class AutoCompletePopup(tk.Toplevel):
        def __init__(self, editor, on_select):
            super().__init__(editor)
            self.editor = editor
            self.on_select = on_select
            self.overrideredirect(True)
            self.configure(bg=THEME["border"])
            self.attributes("-topmost", True)
            self.items = []

            self.listbox = tk.Listbox(
                self,
                bg=THEME["bg_card"],
                fg=THEME["text_main"],
                selectbackground=THEME["accent"],
                selectforeground="#ffffff",
                relief="flat",
                bd=1,
                highlightthickness=0,
                font=("Consolas", 10),
                width=32,
                height=8
            )
            self.listbox.pack(fill="both", expand=True, padx=1, pady=1)
            self.listbox.bind("<Double-Button-1>", lambda e: self._choose())
            self.withdraw()

        def show_suggestions(self, x, y, suggestions):
            self.items = suggestions
            if not suggestions:
                self.hide()
                return
            self.listbox.delete(0, "end")
            for icon, label in suggestions:
                self.listbox.insert("end", f" {icon}  {label}")
            self.listbox.selection_set(0)
            self.geometry(f"+{x}+{y}")
            self.deiconify()
            self.lift()

        def hide(self):
            self.withdraw()

        def is_visible(self):
            return self.winfo_ismapped()

        def next(self):
            sel = self.listbox.curselection()
            if sel:
                idx = (sel[0] + 1) % self.listbox.size()
            else:
                idx = 0
            self.listbox.selection_clear(0, "end")
            self.listbox.selection_set(idx)
            self.listbox.see(idx)

        def prev(self):
            sel = self.listbox.curselection()
            if sel:
                idx = (sel[0] - 1) % self.listbox.size()
            else:
                idx = self.listbox.size() - 1
            self.listbox.selection_clear(0, "end")
            self.listbox.selection_set(idx)
            self.listbox.see(idx)

        def _choose(self):
            sel = self.listbox.curselection()
            if sel and sel[0] < len(self.items):
                item = self.items[sel[0]][1]
                self.hide()
                self.on_select(item)

        def choose_current(self):
            self._choose()


    # ----------------- Code Editor Widget -----------------
    class ModernCodeEditor(tk.Frame):
        def __init__(self, master, on_change=None, on_cursor=None, **kwargs):
            super().__init__(master, bg=THEME["bg_editor"], **kwargs)
            self.on_change = on_change
            self.on_cursor = on_cursor
            self._highlight_timer = None
            self.breakpoints = set()

            # Fonts
            self.editor_font = ("Consolas", 11)
            for f in ("Cascadia Code", "JetBrains Mono", "Consolas", "Courier New"):
                if f in tkfont.families():
                    self.editor_font = (f, 11)
                    break

            # Line numbers & Gutter
            self.gutter = tk.Canvas(self, width=54, bg=THEME["bg_gutter"], highlightthickness=0, bd=0)
            self.gutter.pack(side="left", fill="y")
            self.gutter.bind("<Button-1>", self._on_gutter_click)

            # Text frame
            text_frame = tk.Frame(self, bg=THEME["bg_editor"])
            text_frame.pack(side="left", fill="both", expand=True)

            self.text = tk.Text(
                text_frame,
                wrap="none",
                undo=True,
                bg=THEME["bg_editor"],
                fg=THEME["text_main"],
                insertbackground=THEME["accent3"],
                selectbackground=THEME["bg_selection"],
                selectforeground="#ffffff",
                font=self.editor_font,
                relief="flat",
                bd=0,
                padx=10,
                pady=10,
                insertwidth=2,
                tabs="    ",
                spacing1=2,
                spacing3=2
            )
            y_scroll = ttk.Scrollbar(text_frame, orient="vertical", command=self._on_scroll)
            x_scroll = ttk.Scrollbar(text_frame, orient="horizontal", command=self.text.xview)
            self.text.configure(yscrollcommand=lambda *a: (y_scroll.set(*a), self._redraw_gutter()))
            self.text.configure(xscrollcommand=x_scroll.set)

            y_scroll.pack(side="right", fill="y")
            x_scroll.pack(side="bottom", fill="x")
            self.text.pack(side="left", fill="both", expand=True)

            # Minimap Canvas (Right-hand overview)
            self.minimap = tk.Canvas(self, width=64, bg=THEME["bg_tabs"], highlightthickness=0, bd=0)
            self.minimap.pack(side="right", fill="y")
            self.minimap.bind("<B1-Motion>", self._on_minimap_click)
            self.minimap.bind("<Button-1>", self._on_minimap_click)

            # Setup Syntax Tags
            self.text.tag_configure("kw", foreground=THEME["syn_keyword"], font=(self.editor_font[0], self.editor_font[1], "bold"))
            self.text.tag_configure("ctrl", foreground=THEME["syn_control"], font=(self.editor_font[0], self.editor_font[1], "bold"))
            self.text.tag_configure("fn", foreground=THEME["syn_fn"])
            self.text.tag_configure("str", foreground=THEME["syn_string"])
            self.text.tag_configure("num", foreground=THEME["syn_number"])
            self.text.tag_configure("comment", foreground=THEME["syn_comment"], font=(self.editor_font[0], self.editor_font[1], "italic"))
            self.text.tag_configure("directive", foreground=THEME["syn_directive"], font=(self.editor_font[0], self.editor_font[1], "bold"))
            self.text.tag_configure("builtin", foreground=THEME["syn_builtin"])
            self.text.tag_configure("module", foreground=THEME["syn_module"], font=(self.editor_font[0], self.editor_font[1], "bold"))
            self.text.tag_configure("line_highlight", background=THEME["bg_hover"])
            self.text.tag_configure("search_match", background="#5b21b6", foreground="#ffffff")
            self.text.tag_configure("err_line", underline=True, underlinefg=THEME["error"])

            # Setup Autocomplete Popup
            self.popup = AutoCompletePopup(self, self._insert_completion)

            # Key bindings
            self.text.bind("<KeyRelease>", self._on_key_release)
            self.text.bind("<ButtonRelease>", lambda e: (self._redraw_gutter(), self._update_cursor()))
            self.text.bind("<MouseWheel>", lambda e: self.after_idle(self._redraw_gutter))
            self.text.bind("<Return>", self._on_enter)
            self.text.bind("<Tab>", self._on_tab)
            self.text.bind("<Shift-Tab>", self._on_shift_tab)
            self.text.bind("<Control-slash>", self._toggle_comment)
            self.text.bind("<Control-d>", self._duplicate_line)
            self.text.bind("<Control-space>", self._force_autocomplete)

            # Bracket pairing
            for ch, close_ch in [("(", ")"), ("[", "]"), ("{", "}"), ('"', '"'), ("'", "'")]:
                self.text.bind(f"<Key-{ch}>", lambda e, c=close_ch: self._auto_pair(e, c))

            self._redraw_gutter()

        def _on_scroll(self, *args):
            self.text.yview(*args)
            self._redraw_gutter()
            self._redraw_minimap()

        def _redraw_gutter(self):
            self.gutter.delete("all")
            i = self.text.index("@0,0")
            curr_line = int(self.text.index("insert").split(".")[0])
            while True:
                dline = self.text.dlineinfo(i)
                if dline is None: break
                y = dline[1]
                linenum = int(str(i).split(".")[0])

                # Current line highlight marker
                if linenum == curr_line:
                    self.gutter.create_rectangle(0, y, 54, y + dline[3], fill=THEME["bg_hover"], width=0)
                    fill_col = THEME["accent3"]
                else:
                    fill_col = THEME["text_dim"]

                # Breakpoint indicator
                if linenum in self.breakpoints:
                    self.gutter.create_oval(6, y + 4, 16, y + 14, fill=THEME["error"], outline="")

                self.gutter.create_text(
                    48, y + 2, anchor="ne",
                    text=str(linenum),
                    fill=fill_col,
                    font=self.editor_font
                )
                i = self.text.index(f"{i}+1line")

        def _redraw_minimap(self):
            self.minimap.delete("all")
            lines = self.text.get("1.0", "end-1c").splitlines()
            w = self.minimap.winfo_width() or 64
            h = self.minimap.winfo_height() or 400
            if not lines: return

            line_step = max(1.5, h / max(len(lines), 1))
            for idx, l in enumerate(lines[:int(h / 1.5)]):
                if not l.strip(): continue
                indent = len(l) - len(l.lstrip())
                length = min(w - 8, len(l.strip()) * 1.5)
                y = idx * line_step
                col = THEME["accent"] if "fn " in l else THEME["border"]
                self.minimap.create_line(4 + indent, y, 4 + indent + length, y, fill=col, width=1)

        def _on_gutter_click(self, event):
            idx = self.text.index(f"@0,{event.y}")
            line_no = int(idx.split(".")[0])
            if line_no in self.breakpoints:
                self.breakpoints.remove(line_no)
            else:
                self.breakpoints.add(line_no)
            self._redraw_gutter()

        def _on_minimap_click(self, event):
            h = self.minimap.winfo_height() or 400
            ratio = max(0.0, min(1.0, event.y / h))
            self.text.yview_moveto(ratio)
            self._redraw_gutter()

        def _on_key_release(self, event):
            # Popup navigation
            if self.popup.is_visible():
                if event.keysym in ("Up", "Down", "Escape"):
                    if event.keysym == "Up":
                        self.popup.prev()
                        return "break"
                    elif event.keysym == "Down":
                        self.popup.next()
                        return "break"
                    elif event.keysym == "Escape":
                        self.popup.hide()
                        return "break"

            self._redraw_gutter()
            self._update_cursor()
            if self.on_change:
                self.on_change()

            # Debounce highlight and autocomplete
            if self._highlight_timer:
                self.after_cancel(self._highlight_timer)
            self._highlight_timer = self.after(120, self._highlight_and_suggest)

        def _update_cursor(self):
            # Highlight current line
            self.text.tag_remove("line_highlight", "1.0", "end")
            curr_line = self.text.index("insert linestart")
            curr_end = self.text.index("insert lineend+1c")
            self.text.tag_add("line_highlight", curr_line, curr_end)
            if self.on_cursor:
                idx = self.text.index("insert")
                l, c = idx.split(".")
                self.on_cursor(int(l), int(c) + 1)

        def _on_enter(self, event):
            if self.popup.is_visible():
                self.popup.choose_current()
                return "break"
            # Auto indent
            idx = self.text.index("insert")
            line_start = f"{idx.split('.')[0]}.0"
            line_text = self.text.get(line_start, idx)
            indent = re.match(r"^(\s*)", line_text).group(1)
            stripped = line_text.strip()
            if stripped.endswith(":") or any(stripped.startswith(k) for k in ("fn", "if", "while", "loop", "safe")):
                if stripped.endswith(":"):
                    indent += "    "
            self.text.insert("insert", "\n" + indent)
            self._redraw_gutter()
            return "break"

        def _on_tab(self, event):
            if self.popup.is_visible():
                self.popup.choose_current()
                return "break"
            try:
                start = self.text.index("sel.first linestart")
                end = self.text.index("sel.last lineend")
                lines = self.text.get(start, end).split("\n")
                self.text.delete(start, end)
                self.text.insert(start, "\n".join("    " + l for l in lines))
                return "break"
            except tk.TclError:
                self.text.insert("insert", "    ")
                return "break"

        def _on_shift_tab(self, event):
            try:
                start = self.text.index("sel.first linestart")
                end = self.text.index("sel.last lineend")
                lines = self.text.get(start, end).split("\n")
                unindented = [l[4:] if l.startswith("    ") else (l[1:] if l.startswith("\t") else l) for l in lines]
                self.text.delete(start, end)
                self.text.insert(start, "\n".join(unindented))
                return "break"
            except tk.TclError:
                ls = self.text.index("insert linestart")
                line = self.text.get(ls, f"{ls} lineend")
                if line.startswith("    "):
                    self.text.delete(ls, f"{ls}+4c")
                return "break"

        def _auto_pair(self, event, close_char):
            # Auto-close brackets/quotes
            self.text.insert("insert", event.char + close_char)
            self.text.mark_set("insert", "insert-1c")
            return "break"

        def _toggle_comment(self, event):
            try:
                start = self.text.index("sel.first linestart")
                end = self.text.index("sel.last lineend")
                lines = self.text.get(start, end).split("\n")
                all_commented = all(l.strip().startswith("#") or not l.strip() for l in lines)
                new_lines = []
                for l in lines:
                    if all_commented:
                        new_lines.append(re.sub(r"^(\s*)#\s?", r"\1", l))
                    else:
                        new_lines.append(re.sub(r"^(\s*)", r"\1# ", l))
                self.text.delete(start, end)
                self.text.insert(start, "\n".join(new_lines))
            except tk.TclError:
                ls = self.text.index("insert linestart")
                le = self.text.index("insert lineend")
                line = self.text.get(ls, le)
                if line.strip().startswith("#"):
                    new_line = re.sub(r"^(\s*)#\s?", r"\1", line)
                else:
                    new_line = re.sub(r"^(\s*)", r"\1# ", line)
                self.text.delete(ls, le)
                self.text.insert(ls, new_line)
            self._highlight_and_suggest()
            return "break"

        def _duplicate_line(self, event):
            idx = self.text.index("insert")
            ls = self.text.index("insert linestart")
            le = self.text.index("insert lineend")
            line = self.text.get(ls, le)
            self.text.insert(le, "\n" + line)
            return "break"

        def _force_autocomplete(self, event=None):
            self._trigger_autocomplete(force=True)
            return "break"

        def _highlight_and_suggest(self):
            self._highlight()
            self._trigger_autocomplete()
            self._redraw_minimap()

        def _highlight(self):
            content = self.text.get("1.0", "end-1c")
            # Clear existing tags
            for t in ("kw", "ctrl", "fn", "str", "num", "comment", "directive", "builtin", "module"):
                self.text.tag_remove(t, "1.0", "end")

            # Directives
            for m in re.finditer(r'\bRNM\s*=\s*(?:ZCOM|ZITR|ZJIT|XCOM|XITR|ITR|AI)\b|USE\s+MODEL\b', content):
                self.text.tag_add("directive", f"1.0+{m.start()}c", f"1.0+{m.end()}c")

            # Strings
            for m in re.finditer(r'"(?:\\.|[^"\\])*"|\'(?:\\.|[^\'\\])*\'', content):
                self.text.tag_add("str", f"1.0+{m.start()}c", f"1.0+{m.end()}c")

            # Comments
            for m in re.finditer(r'#[^\n]*', content):
                s, e = m.span()
                # Ensure not inside string
                if not any(self.text.compare(f"1.0+{s}c", ">=", r[0]) and self.text.compare(f"1.0+{s}c", "<", r[1])
                           for r in [self.text.tag_ranges("str")[i:i+2] for i in range(0, len(self.text.tag_ranges("str")), 2)]):
                    self.text.tag_add("comment", f"1.0+{s}c", f"1.0+{e}c")

            # Numbers
            for m in re.finditer(r'\b(?:\d+\.?\d*|\d*\.\d+)(?:[eE][+-]?\d+)?\b|0x[0-9a-fA-F]+\b', content):
                self.text.tag_add("num", f"1.0+{m.start()}c", f"1.0+{m.end()}c")

            # Modules
            mod_pattern = r'\b(' + '|'.join(XPP_MODULES) + r')\b'
            for m in re.finditer(mod_pattern, content):
                self.text.tag_add("module", f"1.0+{m.start()}c", f"1.0+{m.end()}c")

            # Keywords
            kw_pattern = r'\b(' + '|'.join(XPP_KEYWORDS) + r')\b'
            for m in re.finditer(kw_pattern, content):
                self.text.tag_add("kw", f"1.0+{m.start()}c", f"1.0+{m.end()}c")

            # Builtins
            builtin_pattern = r'\b(' + '|'.join(XPP_BUILTINS) + r')\b'
            for m in re.finditer(builtin_pattern, content):
                self.text.tag_add("builtin", f"1.0+{m.start()}c", f"1.0+{m.end()}c")

            # Function declarations
            for m in re.finditer(r'\bfn\s+([A-Za-z_]\w*)', content):
                self.text.tag_add("fn", f"1.0+{m.start(1)}c", f"1.0+{m.end(1)}c")

        def _trigger_autocomplete(self, force=False):
            # Inspect prefix behind cursor
            insert_idx = self.text.index("insert")
            line_str = self.text.get(f"{insert_idx} linestart", insert_idx)
            # Check module member lookup e.g. mathX.sq
            m_dot = re.search(r'([A-Za-z_]\w*)\.([A-Za-z_]\w*)$', line_str)
            if m_dot:
                mod_name, prefix = m_dot.group(1), m_dot.group(2)
                if mod_name in MODULE_MEMBERS:
                    matches = [("⚡", f) for f in MODULE_MEMBERS[mod_name] if f.startswith(prefix)]
                    self._show_popup(matches)
                    return

            m_word = re.search(r'([A-Za-z_]\w{1,})$', line_str)
            if m_word or force:
                prefix = m_word.group(1) if m_word else ""
                suggs = []
                for kw in XPP_KEYWORDS:
                    if kw.startswith(prefix) and kw != prefix:
                        suggs.append(("💎", kw))
                for mod in XPP_MODULES:
                    if mod.startswith(prefix) and mod != prefix:
                        suggs.append(("📦", mod))
                for b in XPP_BUILTINS:
                    if b.startswith(prefix) and b != prefix:
                        suggs.append(("⚙", b))
                # Collect user defined functions in file
                content = self.text.get("1.0", "end-1c")
                for fn_m in re.finditer(r'\bfn\s+([A-Za-z_]\w*)', content):
                    fname = fn_m.group(1)
                    if fname.startswith(prefix) and fname != prefix:
                        suggs.append(("ƒ", fname))
                if suggs:
                    self._show_popup(suggs[:10])
                else:
                    self.popup.hide()
            else:
                self.popup.hide()

        def _show_popup(self, suggestions):
            bbox = self.text.bbox("insert")
            if not bbox: return
            x = self.text.winfo_rootx() + bbox[0]
            y = self.text.winfo_rooty() + bbox[1] + bbox[3] + 2
            self.popup.show_suggestions(x, y, suggestions)

        def _insert_completion(self, word):
            insert_idx = self.text.index("insert")
            line_str = self.text.get(f"{insert_idx} linestart", insert_idx)
            m = re.search(r'([A-Za-z_]\w*)$', line_str)
            if m:
                start_c = len(m.group(1))
                self.text.delete(f"insert-{start_c}c", "insert")
            self.text.insert("insert", word)
            self._highlight_and_suggest()

        def get_text(self):
            return self.text.get("1.0", "end-1c")

        def set_text(self, text):
            self.text.delete("1.0", "end")
            self.text.insert("1.0", text)
            self.text.edit_reset()
            self._highlight()
            self._redraw_gutter()
            self._redraw_minimap()


    # ----------------- Main Xite IDE Application -----------------
    class XiteIDE(tk.Tk):
        def __init__(self):
            super().__init__()
            self.title("Xite v0.4.9 – Next-Gen X++ IDE")
            self.geometry("1380x880")
            self.minsize(960, 600)
            self.configure(bg=THEME["bg_root"])

            # Set transparent window icon
            self._apply_app_icon()

            # State
            self.workspace_root = REPO_ROOT
            self.open_tabs = {}  # filepath -> {"editor": ModernCodeEditor, "frame": tk.Frame, "dirty": False}
            self.active_file = None
            self.active_sidebar_tab = "explorer"
            self.mode_var = tk.StringVar(value="ZITR")

            self._configure_styles()
            self._build_header_toolbar()
            self._build_main_workspace()
            self._build_bottom_panel()
            self._build_status_bar()
            self._bind_global_shortcuts()

            # Auto-open default files
            self.after(100, self._open_initial_files)

        def _apply_app_icon(self):
            ico_path = os.path.join(REPO_ROOT, "icons", "xpp.ico")
            png_path = os.path.join(REPO_ROOT, "icons", "xpp-logo-128.png")
            try:
                if os.path.exists(ico_path) and os.name == "nt":
                    self.iconbitmap(ico_path)
                elif os.path.exists(png_path):
                    img = tk.PhotoImage(file=png_path)
                    self.iconphoto(False, img)
            except Exception:
                pass

        def _configure_styles(self):
            style = ttk.Style(self)
            try:
                style.theme_use("clam")
            except Exception:
                pass
            style.configure("TFrame", background=THEME["bg_root"])
            style.configure("Treeview",
                background=THEME["bg_sidebar"],
                foreground=THEME["text_main"],
                fieldbackground=THEME["bg_sidebar"],
                borderwidth=0,
                font=("Segoe UI", 9),
                rowheight=24
            )
            style.map("Treeview", background=[("selected", THEME["bg_selection"])],
                                 foreground=[("selected", "#ffffff")])
            style.configure("Treeview.Heading", background=THEME["bg_sidebar"], foreground=THEME["text_muted"], borderwidth=0)
            style.layout("Treeview", [('Treeview.treearea', {'sticky': 'nswe'})])
            style.configure("Vertical.TScrollbar", background=THEME["border"], troughcolor=THEME["bg_root"], borderwidth=0)
            style.configure("Horizontal.TScrollbar", background=THEME["border"], troughcolor=THEME["bg_root"], borderwidth=0)

        # ----------------- UI Builders -----------------
        def _build_header_toolbar(self):
            tb = tk.Frame(self, bg=THEME["bg_titlebar"], height=44)
            tb.pack(side="top", fill="x")
            tb.pack_propagate(False)

            # Left Brand Title
            brand_box = tk.Frame(tb, bg=THEME["bg_titlebar"])
            brand_box.pack(side="left", padx=(14, 16))
            tk.Label(brand_box, text="XITE", bg=THEME["bg_titlebar"], fg=THEME["accent3"],
                     font=("Segoe UI Black", 12)).pack(side="left")
            tk.Label(brand_box, text=" v0.4.9", bg=THEME["bg_titlebar"], fg=THEME["text_muted"],
                     font=("Segoe UI", 8)).pack(side="left", pady=(3, 0))

            def btn(parent, text, cmd, bg_col=THEME["bg_card"], fg_col=THEME["text_main"]):
                b = tk.Button(parent, text=text, command=cmd, bg=bg_col, fg=fg_col,
                              activebackground=THEME["bg_hover"], activeforeground="#ffffff",
                              bd=0, padx=10, pady=5, font=("Segoe UI Semibold", 8), cursor="hand2")
                b.pack(side="left", padx=3, pady=6)
                return b

            btn(tb, "📁 Open Folder", self.open_folder_dialog)
            btn(tb, "💾 Save", self.save_current_file)
            btn(tb, "✨ Format (x fmt)", self.format_current_file)
            btn(tb, "🔍 Check (x check)", self.lint_current_file)
            btn(tb, "🧪 Run Tests", self.run_test_suite)

            # Engine Selector Pill
            pill = tk.Frame(tb, bg=THEME["bg_card"], padx=6, pady=2)
            pill.pack(side="left", padx=12)
            tk.Label(pill, text="Engine:", bg=THEME["bg_card"], fg=THEME["text_dim"],
                     font=("Segoe UI", 8)).pack(side="left", padx=(2, 4))
            engine_combo = ttk.Combobox(pill, textvariable=self.mode_var,
                                        values=["ZITR", "ZCOM", "ZJIT", "XITR", "XCOM", "ITR", "AI"],
                                        width=7, state="readonly", font=("Segoe UI Semibold", 9))
            engine_combo.pack(side="left")

            # Main Action Run Button
            btn(tb, "▶ Run (F5)", self.run_active_file, bg_col=THEME["accent"], fg_col="#ffffff")

            # Right Controls
            r_frame = tk.Frame(tb, bg=THEME["bg_titlebar"])
            r_frame.pack(side="right", padx=12)
            btn(r_frame, "💻 Terminal (Ctrl+`)", self.toggle_bottom_panel)
            btn(r_frame, "⚡ Command Palette", self.open_command_palette)

        def _build_main_workspace(self):
            # Splitter: Activity Bar + Sidebar + Editor Area
            self.work_split = tk.PanedWindow(self, orient="horizontal", bg=THEME["border"], bd=0, sashwidth=2)
            self.work_split.pack(fill="both", expand=True)

            # 1. Activity Bar (Far Left Dock)
            activity = tk.Frame(self.work_split, bg=THEME["bg_activity"], width=48)
            activity.pack_propagate(False)

            def act_icon(icon_char, tab_name, tooltip):
                b = tk.Button(activity, text=icon_char, command=lambda: self.switch_sidebar_tab(tab_name),
                              bg=THEME["bg_activity"], fg=THEME["text_muted"],
                              activebackground=THEME["bg_hover"], activeforeground=THEME["accent3"],
                              bd=0, font=("Segoe UI Emoji", 13), pady=8, cursor="hand2")
                b.pack(fill="x", pady=2)
                return b

            act_icon("📁", "explorer", "Explorer")
            act_icon("🔍", "search", "Search in Workspace")
            act_icon("🌿", "git", "Source Control")
            act_icon("📦", "xpm", "XPM Packages")
            act_icon("🤖", "ai", "AI Assist")
            act_icon("⚙", "settings", "Settings")

            self.work_split.add(activity, width=48, minsize=48)

            # 2. Collapsible Sidebar Panel
            self.sidebar_frame = tk.Frame(self.work_split, bg=THEME["bg_sidebar"], width=280)
            self.sidebar_frame.pack_propagate(False)
            self._build_sidebar_contents()
            self.work_split.add(self.sidebar_frame, width=280, minsize=180)

            # 3. Editor Multi-Tab Container
            self.editor_container = tk.Frame(self.work_split, bg=THEME["bg_root"])
            self._build_editor_area()
            self.work_split.add(self.editor_container, minsize=400)

        def _build_sidebar_contents(self):
            # Top title of sidebar
            self.side_header = tk.Frame(self.sidebar_frame, bg=THEME["bg_sidebar"], height=32)
            self.side_header.pack(fill="x", padx=10, pady=(8, 4))
            self.side_title_lbl = tk.Label(self.side_header, text="EXPLORER", bg=THEME["bg_sidebar"],
                                           fg=THEME["text_muted"], font=("Segoe UI Semibold", 8))
            self.side_title_lbl.pack(side="left")

            # Content container for switching tabs
            self.side_body = tk.Frame(self.sidebar_frame, bg=THEME["bg_sidebar"])
            self.side_body.pack(fill="both", expand=True)

            # 1. Explorer View
            self.explorer_frame = tk.Frame(self.side_body, bg=THEME["bg_sidebar"])
            self.tree = ttk.Treeview(self.explorer_frame, show="tree", selectmode="browse")
            self.tree.pack(fill="both", expand=True, padx=4, pady=4)
            self.tree.bind("<Double-1>", self._on_tree_double_click)
            self.tree.bind("<<TreeviewOpen>>", self._on_tree_expand)

            # Explorer quick actions
            exp_actions = tk.Frame(self.explorer_frame, bg=THEME["bg_sidebar"])
            exp_actions.pack(fill="x", padx=6, pady=2)
            tk.Button(exp_actions, text="+ File", command=self.create_new_file_dialog,
                      bg=THEME["bg_card"], fg=THEME["text_main"], bd=0, font=("Segoe UI", 7), padx=6).pack(side="left", padx=2)
            tk.Button(exp_actions, text="+ Folder", command=self.create_new_folder_dialog,
                      bg=THEME["bg_card"], fg=THEME["text_main"], bd=0, font=("Segoe UI", 7), padx=6).pack(side="left", padx=2)
            tk.Button(exp_actions, text="Refresh", command=self.refresh_file_tree,
                      bg=THEME["bg_card"], fg=THEME["text_main"], bd=0, font=("Segoe UI", 7), padx=6).pack(side="right", padx=2)

            # 2. Search in Workspace View
            self.search_frame = tk.Frame(self.side_body, bg=THEME["bg_sidebar"])
            tk.Label(self.search_frame, text="Search All Files:", bg=THEME["bg_sidebar"], fg=THEME["text_muted"],
                     font=("Segoe UI", 8)).pack(anchor="w", padx=8, pady=(6, 2))
            self.search_entry = tk.Entry(self.search_frame, bg=THEME["bg_input"], fg=THEME["text_main"],
                                         insertbackground=THEME["accent3"], bd=0, font=("Segoe UI", 9))
            self.search_entry.pack(fill="x", padx=8, pady=4)
            self.search_entry.bind("<Return>", lambda e: self.perform_workspace_search())

            s_opts = tk.Frame(self.search_frame, bg=THEME["bg_sidebar"])
            s_opts.pack(fill="x", padx=8, pady=2)
            tk.Button(s_opts, text="Find", command=self.perform_workspace_search,
                      bg=THEME["accent"], fg="#ffffff", bd=0, font=("Segoe UI", 8), padx=10).pack(side="left")

            self.search_results = tk.Listbox(self.search_frame, bg=THEME["bg_sidebar"], fg=THEME["text_main"],
                                             selectbackground=THEME["bg_selection"], selectforeground="#ffffff",
                                             font=("Segoe UI", 8), bd=0, highlightthickness=0)
            self.search_results.pack(fill="both", expand=True, padx=8, pady=6)
            self.search_results.bind("<Double-Button-1>", self._on_search_result_click)

            # 3. XPM Package Manager View
            self.xpm_frame = tk.Frame(self.side_body, bg=THEME["bg_sidebar"])
            tk.Label(self.xpm_frame, text="Install Package (github.com/user/lib@tag):", bg=THEME["bg_sidebar"],
                     fg=THEME["text_muted"], font=("Segoe UI", 8)).pack(anchor="w", padx=8, pady=(8, 2))
            self.pkg_input = tk.Entry(self.xpm_frame, bg=THEME["bg_input"], fg=THEME["text_main"],
                                      insertbackground=THEME["accent3"], bd=0, font=("Segoe UI", 9))
            self.pkg_input.pack(fill="x", padx=8, pady=4)
            tk.Button(self.xpm_frame, text="Install Package", command=self._install_pkg_gui,
                      bg=THEME["accent"], fg="#ffffff", bd=0, font=("Segoe UI Semibold", 8), pady=4).pack(fill="x", padx=8, pady=2)

            tk.Label(self.xpm_frame, text="Installed Packages:", bg=THEME["bg_sidebar"], fg=THEME["text_muted"],
                     font=("Segoe UI", 8)).pack(anchor="w", padx=8, pady=(12, 2))
            self.pkg_listbox = tk.Listbox(self.xpm_frame, bg=THEME["bg_sidebar"], fg=THEME["text_main"],
                                          selectbackground=THEME["bg_selection"], bd=0, highlightthickness=0, font=("Segoe UI", 8))
            self.pkg_listbox.pack(fill="both", expand=True, padx=8, pady=4)

            # 4. Git SCM View
            self.git_frame = tk.Frame(self.side_body, bg=THEME["bg_sidebar"])
            self.git_status_lbl = tk.Label(self.git_frame, text="Git Status:", bg=THEME["bg_sidebar"],
                                           fg=THEME["accent3"], font=("Segoe UI Semibold", 8))
            self.git_status_lbl.pack(anchor="w", padx=8, pady=(8, 2))
            self.git_files = tk.Listbox(self.git_frame, bg=THEME["bg_sidebar"], fg=THEME["text_main"],
                                        selectbackground=THEME["bg_selection"], bd=0, highlightthickness=0, font=("Consolas", 8))
            self.git_files.pack(fill="both", expand=True, padx=8, pady=4)
            tk.Button(self.git_frame, text="Refresh Git Status", command=self._refresh_git,
                      bg=THEME["bg_card"], fg=THEME["text_main"], bd=0, font=("Segoe UI", 8), pady=3).pack(fill="x", padx=8, pady=4)

            # Default to Explorer
            self.explorer_frame.pack(fill="both", expand=True)
            self.refresh_file_tree()

        def switch_sidebar_tab(self, tab_name):
            self.active_sidebar_tab = tab_name
            for frame in (self.explorer_frame, self.search_frame, self.xpm_frame, self.git_frame):
                frame.pack_forget()

            if tab_name == "explorer":
                self.side_title_lbl.configure(text="EXPLORER")
                self.explorer_frame.pack(fill="both", expand=True)
            elif tab_name == "search":
                self.side_title_lbl.configure(text="SEARCH")
                self.search_frame.pack(fill="both", expand=True)
                self.search_entry.focus_set()
            elif tab_name == "xpm":
                self.side_title_lbl.configure(text="XPM PACKAGES")
                self.xpm_frame.pack(fill="both", expand=True)
                self._refresh_xpm_list()
            elif tab_name == "git":
                self.side_title_lbl.configure(text="SOURCE CONTROL")
                self.git_frame.pack(fill="both", expand=True)
                self._refresh_git()

        def _build_editor_area(self):
            # Top Tab Bar
            self.tab_bar = tk.Frame(self.editor_container, bg=THEME["bg_tabs"], height=32)
            self.tab_bar.pack(side="top", fill="x")
            self.tab_bar.pack_propagate(False)

            # Breadcrumbs Header
            self.bread_bar = tk.Frame(self.editor_container, bg=THEME["bg_editor"], height=24)
            self.bread_bar.pack(side="top", fill="x")
            self.bread_bar.pack_propagate(False)
            self.bread_lbl = tk.Label(self.bread_bar, text="welcome.xp", bg=THEME["bg_editor"],
                                      fg=THEME["text_dim"], font=("Segoe UI", 8))
            self.bread_lbl.pack(side="left", padx=12)

            # Active Tab Editor Display Frame
            self.tab_editor_frame = tk.Frame(self.editor_container, bg=THEME["bg_editor"])
            self.tab_editor_frame.pack(side="top", fill="both", expand=True)

        def _build_bottom_panel(self):
            # Collapsible Bottom Multi-Panel (Terminal, Output, Problems)
            self.bottom_panel = tk.Frame(self, bg=THEME["bg_panel"], height=250)
            self.bottom_panel.pack(side="bottom", fill="x")
            self.bottom_panel.pack_propagate(False)

            # Bottom Tabs Selector
            p_bar = tk.Frame(self.bottom_panel, bg=THEME["bg_titlebar"], height=28)
            p_bar.pack(side="top", fill="x")
            p_bar.pack_propagate(False)

            self.panel_mode = "terminal"

            def p_tab(txt, mode):
                b = tk.Button(p_bar, text=txt, command=lambda: self.switch_bottom_tab(mode),
                              bg=THEME["bg_titlebar"], fg=THEME["text_muted"],
                              activebackground=THEME["bg_hover"], activeforeground="#ffffff",
                              bd=0, padx=10, font=("Segoe UI Semibold", 8), cursor="hand2")
                b.pack(side="left")
                return b

            self.btn_tab_term = p_tab("TERMINAL", "terminal")
            self.btn_tab_out = p_tab("OUTPUT", "output")
            self.btn_tab_prob = p_tab("PROBLEMS", "problems")

            # Controls right
            tk.Button(p_bar, text="✕", command=self.toggle_bottom_panel,
                      bg=THEME["bg_titlebar"], fg=THEME["text_muted"], bd=0, padx=8,
                      font=("Segoe UI", 8), cursor="hand2").pack(side="right")

            # Tab 1: Interactive Terminal
            self.terminal = InteractiveTerminal(self.bottom_panel, working_dir=self.workspace_root)
            self.terminal.pack(fill="both", expand=True)

            # Tab 2: Build / Run Output
            self.output_frame = tk.Frame(self.bottom_panel, bg=THEME["bg_terminal"])
            self.output_text = tk.Text(self.output_frame, bg=THEME["bg_terminal"], fg=THEME["text_main"],
                                       font=("Consolas", 10), bd=0, relief="flat", padx=10, pady=8, state="disabled")
            self.output_text.pack(fill="both", expand=True)
            self.output_text.tag_configure("ok", foreground=THEME["success"])
            self.output_text.tag_configure("err", foreground=THEME["error"])
            self.output_text.tag_configure("info", foreground=THEME["accent3"])

            # Tab 3: Problems List
            self.problems_frame = tk.Frame(self.bottom_panel, bg=THEME["bg_terminal"])
            self.problems_tree = ttk.Treeview(self.problems_frame, columns=("file", "line", "msg"), show="headings")
            self.problems_tree.heading("file", text="File")
            self.problems_tree.heading("line", text="Line")
            self.problems_tree.heading("msg", text="Problem Message")
            self.problems_tree.column("file", width=160)
            self.problems_tree.column("line", width=60)
            self.problems_tree.column("msg", width=600)
            self.problems_tree.pack(fill="both", expand=True)
            self.problems_tree.bind("<Double-1>", self._on_problem_click)

            self.bottom_panel_visible = True

        def switch_bottom_tab(self, mode):
            self.panel_mode = mode
            self.terminal.pack_forget()
            self.output_frame.pack_forget()
            self.problems_frame.pack_forget()

            if mode == "terminal":
                self.terminal.pack(fill="both", expand=True)
            elif mode == "output":
                self.output_frame.pack(fill="both", expand=True)
            elif mode == "problems":
                self.problems_frame.pack(fill="both", expand=True)

        def toggle_bottom_panel(self):
            if self.bottom_panel_visible:
                self.bottom_panel.pack_forget()
                self.bottom_panel_visible = False
            else:
                self.bottom_panel.pack(side="bottom", fill="x")
                self.bottom_panel_visible = True

        def _build_status_bar(self):
            sb = tk.Frame(self, bg=THEME["bg_status"], height=24)
            sb.pack(side="bottom", fill="x")
            sb.pack_propagate(False)

            self.sb_left = tk.Label(sb, text=" Ready • X++ v0.4.9", bg=THEME["bg_status"],
                                    fg=THEME["text_muted"], font=("Segoe UI", 8))
            self.sb_left.pack(side="left", padx=8)

            self.sb_right = tk.Label(sb, text="Ln 1, Col 1  •  Spaces: 4  •  UTF-8  •  X++  •  [ZITR]",
                                     bg=THEME["bg_status"], fg=THEME["text_muted"], font=("Segoe UI", 8))
            self.sb_right.pack(side="right", padx=12)

        def _bind_global_shortcuts(self):
            self.bind("<Control-s>", lambda e: (self.save_current_file(), "break"))
            self.bind("<Control-o>", lambda e: (self.open_file_dialog(), "break"))
            self.bind("<Control-n>", lambda e: (self.new_file_tab(), "break"))
            self.bind("<Control-w>", lambda e: (self.close_current_tab(), "break"))
            self.bind("<F5>", lambda e: (self.run_active_file(), "break"))
            self.bind("<F6>", lambda e: (self.run_test_suite(), "break"))
            self.bind("<F7>", lambda e: (self.lint_current_file(), "break"))
            self.bind("<Control-grave>", lambda e: (self.toggle_bottom_panel(), "break"))
            self.bind("<Control-Shift-P>", lambda e: (self.open_command_palette(), "break"))
            self.bind("<F1>", lambda e: (self.open_command_palette(), "break"))

        # ----------------- Tab & Editor Management -----------------
        def open_file_path(self, path):
            path = os.path.abspath(path)
            if path in self.open_tabs:
                self.switch_to_tab(path)
                return

            try:
                with open(path, "r", encoding="utf-8", errors="replace") as f:
                    content = f.read()
            except Exception as e:
                messagebox.showerror("Error Opening File", str(e))
                return

            # Create new editor tab
            editor = ModernCodeEditor(
                self.tab_editor_frame,
                on_change=lambda: self._on_file_modified(path),
                on_cursor=lambda l, c: self._on_cursor_move(l, c)
            )
            editor.set_text(content)

            tab_btn = tk.Button(
                self.tab_bar,
                text=f"  {os.path.basename(path)}  ×",
                command=lambda: self.switch_to_tab(path),
                bg=THEME["bg_tab_active"],
                fg=THEME["text_main"],
                activebackground=THEME["bg_hover"],
                activeforeground="#ffffff",
                bd=0,
                padx=8,
                pady=4,
                font=("Segoe UI", 8),
                cursor="hand2"
            )
            tab_btn.pack(side="left", padx=1, pady=2)

            self.open_tabs[path] = {
                "editor": editor,
                "tab_btn": tab_btn,
                "dirty": False
            }
            self.switch_to_tab(path)

        def switch_to_tab(self, path):
            if path not in self.open_tabs: return
            self.active_file = path

            # Hide all editors, show selected
            for p, info in self.open_tabs.items():
                info["editor"].pack_forget()
                info["tab_btn"].configure(bg=THEME["bg_tabs"], fg=THEME["text_muted"])

            active_info = self.open_tabs[path]
            active_info["editor"].pack(fill="both", expand=True)
            active_info["tab_btn"].configure(bg=THEME["bg_tab_active"], fg=THEME["text_bright"])
            self.bread_lbl.configure(text=path)
            self._update_title()

        def close_current_tab(self):
            if not self.active_file or self.active_file not in self.open_tabs: return
            info = self.open_tabs[self.active_file]
            if info["dirty"]:
                ans = messagebox.askyesnocancel("Unsaved Changes", f"Save changes to {os.path.basename(self.active_file)} before closing?")
                if ans is True:
                    self.save_current_file()
                elif ans is None:
                    return

            info["editor"].destroy()
            info["tab_btn"].destroy()
            del self.open_tabs[self.active_file]

            if self.open_tabs:
                next_path = list(self.open_tabs.keys())[-1]
                self.switch_to_tab(next_path)
            else:
                self.active_file = None
                self.bread_lbl.configure(text="")
                self._update_title()

        def save_current_file(self):
            if not self.active_file: return
            info = self.open_tabs.get(self.active_file)
            if not info: return
            try:
                with open(self.active_file, "w", encoding="utf-8") as f:
                    f.write(info["editor"].get_text())
                info["dirty"] = False
                name = os.path.basename(self.active_file)
                info["tab_btn"].configure(text=f"  {name}  ×")
                self.sb_left.configure(text=f" Saved: {name}", fg=THEME["success"])
                self._update_title()
            except Exception as e:
                messagebox.showerror("Save Failed", str(e))

        def _on_file_modified(self, path):
            if path in self.open_tabs:
                info = self.open_tabs[path]
                if not info["dirty"]:
                    info["dirty"] = True
                    name = os.path.basename(path)
                    info["tab_btn"].configure(text=f" • {name}  ×")
                    self._update_title()

        def _on_cursor_move(self, line, col):
            mode = self.mode_var.get()
            self.sb_right.configure(text=f"Ln {line}, Col {col}  •  Spaces: 4  •  UTF-8  •  X++  •  [{mode}]")

        def _update_title(self):
            if self.active_file:
                info = self.open_tabs.get(self.active_file)
                prefix = "• " if info and info["dirty"] else ""
                self.title(f"{prefix}{os.path.basename(self.active_file)} — Xite v0.4.9 – X++")
            else:
                self.title("Xite v0.4.9 – X++")

        def new_file_tab(self):
            fpath = os.path.join(self.workspace_root, f"untitled_{len(self.open_tabs)+1}.xp")
            with open(fpath, "w", encoding="utf-8") as f:
                f.write("RNM=ZITR\n\nout \"Hello from X++!\"\n")
            self.open_file_path(fpath)
            self.refresh_file_tree()

        # ----------------- File Tree & Explorer -----------------
        def refresh_file_tree(self):
            self.tree.delete(*self.tree.get_children())
            root_id = self.tree.insert("", "end", text=f" 📂 {os.path.basename(self.workspace_root) or self.workspace_root}",
                                       values=[self.workspace_root], open=True)
            self._populate_tree(root_id, self.workspace_root)

        def _populate_tree(self, parent_id, folder):
            try:
                entries = sorted(os.scandir(folder), key=lambda e: (not e.is_dir(), e.name.lower()))
            except PermissionError:
                return

            for ch in self.tree.get_children(parent_id):
                self.tree.delete(ch)

            for e in entries:
                if e.name.startswith(".") and e.name not in (".gitignore",):
                    continue
                icon = "📁 " if e.is_dir() else ("⚡ " if e.name.endswith(".xp") else "📄 ")
                node = self.tree.insert(parent_id, "end", text=f"{icon}{e.name}",
                                        values=[e.path], open=False)
                if e.is_dir():
                    self.tree.insert(node, "end", text="…")

        def _on_tree_expand(self, event):
            item = self.tree.focus()
            if not item: return
            vals = self.tree.item(item, "values")
            if vals and os.path.isdir(vals[0]):
                children = self.tree.get_children(item)
                if children and self.tree.item(children[0], "text") == "…":
                    self._populate_tree(item, vals[0])

        def _on_tree_double_click(self, event):
            item = self.tree.focus()
            if not item: return
            vals = self.tree.item(item, "values")
            if vals and os.path.isfile(vals[0]):
                self.open_file_path(vals[0])

        def open_folder_dialog(self):
            d = filedialog.askdirectory(initialdir=self.workspace_root)
            if d:
                self.workspace_root = os.path.abspath(d)
                self.refresh_file_tree()
                self.sb_left.configure(text=f" Workspace: {os.path.basename(d)}")

        def open_file_dialog(self):
            f = filedialog.askopenfilename(initialdir=self.workspace_root,
                                           filetypes=[("X++ files", "*.xp"), ("All files", "*.*")])
            if f:
                self.open_file_path(f)

        def create_new_file_dialog(self):
            fname = "new_file.xp"
            fpath = os.path.join(self.workspace_root, fname)
            counter = 1
            while os.path.exists(fpath):
                fpath = os.path.join(self.workspace_root, f"new_file_{counter}.xp")
                counter += 1
            with open(fpath, "w", encoding="utf-8") as f:
                f.write("RNM=ZITR\n\n")
            self.refresh_file_tree()
            self.open_file_path(fpath)

        def create_new_folder_dialog(self):
            dpath = os.path.join(self.workspace_root, "new_folder")
            os.makedirs(dpath, exist_ok=True)
            self.refresh_file_tree()

        # ----------------- Execution & Tooling -----------------
        def run_active_file(self):
            if not self.active_file: return
            self.save_current_file()
            mode = self.mode_var.get()

            self.switch_bottom_tab("output")
            if not self.bottom_panel_visible:
                self.toggle_bottom_panel()

            self.output_text.configure(state="normal")
            self.output_text.delete("1.0", "end")
            self.output_text.insert("end", f"── [X++ Runner] Executing {os.path.basename(self.active_file)} ({mode}) ──\n", "info")
            self.output_text.configure(state="disabled")

            def worker():
                t0 = time.time()
                cmd = [sys.executable, "-m", "xpp_core.cli", "run", self.active_file, "--mode", mode]
                env = os.environ.copy()
                env["PYTHONPATH"] = REPO_ROOT + os.pathsep + env.get("PYTHONPATH", "")
                try:
                    res = subprocess.run(cmd, capture_output=True, text=True, cwd=self.workspace_root, env=env)
                    elapsed = (time.time() - t0) * 1000
                    def update_ui():
                        self.output_text.configure(state="normal")
                        if res.stdout:
                            self.output_text.insert("end", res.stdout)
                        if res.stderr:
                            self.output_text.insert("end", res.stderr, "err")
                        if res.returncode == 0:
                            self.output_text.insert("end", f"\n[✔ Finished in {elapsed:.1f}ms with code 0]\n", "ok")
                            self.sb_left.configure(text=f" Finished in {elapsed:.0f}ms", fg=THEME["success"])
                        else:
                            self.output_text.insert("end", f"\n[✖ Exited with code {res.returncode}]\n", "err")
                            self.sb_left.configure(text=f" Error: exit {res.returncode}", fg=THEME["error"])
                        self.output_text.configure(state="disabled")
                    self.after(0, update_ui)
                except Exception as e:
                    self.after(0, lambda: self._append_out(f"[Execution Error]: {e}\n", "err"))

            threading.Thread(target=worker, daemon=True).start()

        def _append_out(self, txt, tag=None):
            self.output_text.configure(state="normal")
            if tag:
                self.output_text.insert("end", txt, tag)
            else:
                self.output_text.insert("end", txt)
            self.output_text.configure(state="disabled")

        def format_current_file(self):
            if not self.active_file: return
            self.save_current_file()
            from xpp_core.diagnostics import format_xpp_code
            info = self.open_tabs.get(self.active_file)
            if info:
                src = info["editor"].get_text()
                formatted = format_xpp_code(src)
                info["editor"].set_text(formatted)
                self.save_current_file()
                self.sb_left.configure(text=" Document Formatted (x fmt)", fg=THEME["success"])

        def lint_current_file(self):
            if not self.active_file: return
            self.save_current_file()
            from xpp_core.diagnostics import check_xpp_file
            self.switch_bottom_tab("problems")
            if not self.bottom_panel_visible:
                self.toggle_bottom_panel()

            self.problems_tree.delete(*self.problems_tree.get_children())
            res = subprocess.run([sys.executable, "-m", "xpp_core.cli", "check", self.active_file],
                                 capture_output=True, text=True)
            if res.returncode == 0:
                self.problems_tree.insert("", "end", values=(os.path.basename(self.active_file), "0", "No syntax issues detected"))
                self.sb_left.configure(text=" Syntax check clean", fg=THEME["success"])
            else:
                for line in res.stderr.splitlines():
                    if "-->" in line:
                        parts = line.split("-->")[-1].strip().split(":")
                        ln = parts[1] if len(parts) > 1 else "1"
                        self.problems_tree.insert("", "end", values=(os.path.basename(self.active_file), ln, line))
                self.sb_left.configure(text=" Syntax issues found", fg=THEME["error"])

        def run_test_suite(self):
            self.switch_bottom_tab("output")
            if not self.bottom_panel_visible:
                self.toggle_bottom_panel()
            self.output_text.configure(state="normal")
            self.output_text.delete("1.0", "end")
            self.output_text.insert("end", "── [X++ Test Suite Runner (x test)] ──\n", "info")
            self.output_text.configure(state="disabled")

            def worker():
                res = subprocess.run([sys.executable, "-m", "xpp_core.cli", "test"],
                                     capture_output=True, text=True, cwd=self.workspace_root)
                def update_ui():
                    self.output_text.configure(state="normal")
                    self.output_text.insert("end", res.stdout)
                    if res.stderr:
                        self.output_text.insert("end", res.stderr, "err")
                    self.output_text.configure(state="disabled")
                self.after(0, update_ui)

            threading.Thread(target=worker, daemon=True).start()

        def _on_problem_click(self, event):
            item = self.problems_tree.focus()
            if not item: return
            vals = self.problems_tree.item(item, "values")
            if vals and len(vals) >= 2:
                try:
                    line_no = int(vals[1])
                    if self.active_file and self.active_file in self.open_tabs:
                        ed = self.open_tabs[self.active_file]["editor"]
                        ed.text.mark_set("insert", f"{line_no}.0")
                        ed.text.see(f"{line_no}.0")
                        ed.text.focus_set()
                except ValueError:
                    pass

        # ----------------- Global Workspace Search -----------------
        def perform_workspace_search(self):
            q = self.search_entry.get().strip()
            if not q: return
            self.search_results.delete(0, "end")
            self.search_matches = []

            for root, _, files in os.walk(self.workspace_root):
                if any(x in root for x in (".git", "__pycache__", ".venv", "build")):
                    continue
                for f in files:
                    if f.endswith((".xp", ".py", ".json", ".md", ".txt")):
                        fpath = os.path.join(root, f)
                        try:
                            with open(fpath, "r", encoding="utf-8", errors="ignore") as fh:
                                for line_idx, line in enumerate(fh, 1):
                                    if q.lower() in line.lower():
                                        preview = f"{f}:{line_idx}: {line.strip()[:40]}"
                                        self.search_results.insert("end", preview)
                                        self.search_matches.append((fpath, line_idx))
                        except Exception:
                            pass

        def _on_search_result_click(self, event):
            sel = self.search_results.curselection()
            if sel and sel[0] < len(self.search_matches):
                fpath, line_no = self.search_matches[sel[0]]
                self.open_file_path(fpath)
                if fpath in self.open_tabs:
                    ed = self.open_tabs[fpath]["editor"]
                    ed.text.mark_set("insert", f"{line_no}.0")
                    ed.text.see(f"{line_no}.0")
                    ed.text.focus_set()

        # ----------------- XPM GUI -----------------
        def _refresh_xpm_list(self):
            self.pkg_listbox.delete(0, "end")
            from xpp_core.pm import get_installed_packages
            pkgs = get_installed_packages(is_global=False)
            for p, v in pkgs.items():
                self.pkg_listbox.insert("end", f" • {p}  ({v.get('version', 'latest')})")

        def _install_pkg_gui(self):
            pkg = self.pkg_input.get().strip()
            if not pkg: return
            self.terminal.send_command(f"{sys.executable} -m xpp_core.cli install {pkg}\n")
            self.switch_bottom_tab("terminal")
            if not self.bottom_panel_visible:
                self.toggle_bottom_panel()

        # ----------------- Git SCM -----------------
        def _refresh_git(self):
            self.git_files.delete(0, "end")
            res = subprocess.run(["git", "status", "--short"], capture_output=True, text=True, cwd=self.workspace_root)
            if res.returncode == 0:
                for line in res.stdout.splitlines():
                    self.git_files.insert("end", " " + line)
                branch_res = subprocess.run(["git", "branch", "--show-current"], capture_output=True, text=True, cwd=self.workspace_root)
                branch = branch_res.stdout.strip() or "main"
                self.git_status_lbl.configure(text=f"Git Branch:  {branch}")
            else:
                self.git_files.insert("end", " Not a git repository")

        # ----------------- Command Palette -----------------
        def open_command_palette(self):
            top = tk.Toplevel(self)
            top.title("Command Palette")
            top.geometry("540x320")
            top.configure(bg=THEME["bg_card"])
            top.attributes("-topmost", True)

            tk.Label(top, text="Type a command:", bg=THEME["bg_card"], fg=THEME["accent3"],
                     font=("Segoe UI Semibold", 9)).pack(anchor="w", padx=12, pady=(10, 4))
            entry = tk.Entry(top, bg=THEME["bg_input"], fg=THEME["text_main"],
                             insertbackground=THEME["accent3"], font=("Segoe UI", 10), bd=0)
            entry.pack(fill="x", padx=12, pady=4)
            entry.focus_set()

            commands = [
                ("Run File with Current Mode", self.run_active_file),
                ("Run Test Suite (x test)", self.run_test_suite),
                ("Format Document (x fmt)", self.format_current_file),
                ("Lint / Check Syntax (x check)", self.lint_current_file),
                ("Toggle Terminal Panel", self.toggle_bottom_panel),
                ("Open Folder", self.open_folder_dialog),
                ("Open File", self.open_file_dialog),
                ("New File Tab", self.new_file_tab),
                ("Save File", self.save_current_file),
                ("Set Engine Mode: ZITR", lambda: self.mode_var.set("ZITR")),
                ("Set Engine Mode: ZCOM", lambda: self.mode_var.set("ZCOM")),
                ("Set Engine Mode: ZJIT", lambda: self.mode_var.set("ZJIT")),
                ("Set Engine Mode: XITR", lambda: self.mode_var.set("XITR")),
                ("Set Engine Mode: XCOM", lambda: self.mode_var.set("XCOM")),
                ("Set Engine Mode: ITR", lambda: self.mode_var.set("ITR")),
                ("Refresh Git Status", self._refresh_git),
                ("Refresh Packages (XPM)", self._refresh_xpm_list),
            ]

            lb = tk.Listbox(top, bg=THEME["bg_card"], fg=THEME["text_main"],
                            selectbackground=THEME["accent"], selectforeground="#ffffff",
                            bd=0, highlightthickness=0, font=("Segoe UI", 9))
            lb.pack(fill="both", expand=True, padx=12, pady=6)

            for name, _ in commands:
                lb.insert("end", f"  > {name}")
            lb.selection_set(0)

            def execute_selected():
                sel = lb.curselection()
                if sel:
                    cmd_fn = commands[sel[0]][1]
                    top.destroy()
                    cmd_fn()

            top.bind("<Return>", lambda e: execute_selected())
            top.bind("<Escape>", lambda e: top.destroy())
            entry.bind("<Down>", lambda e: (lb.focus_set(), lb.selection_set(0)))

        def _open_initial_files(self):
            # Open test.xp or hello.xp or first example
            cands = [
                os.path.join(REPO_ROOT, "test.xp"),
                os.path.join(REPO_ROOT, "examples", "001_mathx_basics.xp"),
                os.path.join(REPO_ROOT, "examples", "hello.xp"),
            ]
            for c in cands:
                if os.path.exists(c):
                    self.open_file_path(c)
                    break


def main():
    if not TK_AVAILABLE:
        print("Xite IDE v0.4.9 – Next-Gen X++ Code Editor & Terminal")
        print("Error: Graphical interface (tkinter) is not available in this environment.")
        print("To run Xite IDE desktop interface on Windows, launch xite.bat or run: python xite.py")
        print("To build standalone Windows executable, run: build_xite_exe.bat")
        print("CLI tools are available via: python3 -m xpp_core.cli --help")
        sys.exit(0)

    app = XiteIDE()
    # Center window
    app.update_idletasks()
    w = 1380
    h = 880
    sw = app.winfo_screenwidth()
    sh = app.winfo_screenheight()
    x = max(0, (sw - w) // 2)
    y = max(0, (sh - h) // 2 - 20)
    app.geometry(f"{w}x{h}+{x}+{y}")
    app.mainloop()


if __name__ == "__main__":
    main()
