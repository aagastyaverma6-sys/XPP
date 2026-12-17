#!/usr/bin/env python3
"""
X++ v0.5.0 – Simple One-Click GUI Installer & Updater
Zero external dependencies (uses built-in tkinter).
Can be packaged into setup.exe on Windows with: build_setup_exe.bat
"""
import os
import queue
import subprocess
import sys
import threading
import tkinter as tk
from pathlib import Path
from tkinter import ttk, messagebox

import contextlib
import io
import shutil

IS_FROZEN = getattr(sys, "frozen", False)
BUNDLE_DIR = Path(getattr(sys, "_MEIPASS", Path(__file__).resolve().parent.parent))
INSTALL_HOME = Path.home() / ".xpp" / "runtime"
ROOT = INSTALL_HOME if IS_FROZEN else Path(__file__).resolve().parent.parent
SETUP_PY = ROOT / "tools" / "xpp_setup.py"
ICON_ICO = (BUNDLE_DIR if IS_FROZEN else ROOT) / "icons" / "xpp.ico"


def _sync_frozen_bundle():
    """When running as setup.exe, copy bundled X++ files to a permanent folder."""
    if not IS_FROZEN:
        return
    INSTALL_HOME.mkdir(parents=True, exist_ok=True)
    for item in ("xpp_core", "examples", "icons", "native", "vscode", "tools", "pyproject.toml", "xite.py", "x_engine.py", "build_xppvm.bat"):
        src = BUNDLE_DIR / item
        dst = INSTALL_HOME / item
        if src.is_dir():
            shutil.copytree(src, dst, dirs_exist_ok=True)
        elif src.is_file():
            shutil.copy2(src, dst)


class XppSetupGUI(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("X++ v0.5.0 Installer & Updater")
        self.geometry("620x480")
        self.minsize(540, 420)
        self.configure(bg="#0f172a")

        if os.name == "nt" and ICON_ICO.exists():
            try:
                self.iconbitmap(str(ICON_ICO))
            except Exception:
                pass

        self.log_queue = queue.Queue()
        self.installing = False

        self._build_ui()
        self.after(80, self._drain_logs)

    def _build_ui(self):
        style = ttk.Style(self)
        style.theme_use("clam")
        style.configure("TProgressbar", troughcolor="#1e293b", background="#38bdf8", thickness=10)

        header = tk.Frame(self, bg="#0f172a", padx=20, pady=16)
        header.pack(fill="x")

        tk.Label(
            header,
            text="X++ v0.5.0 Installer & Updater",
            font=("Segoe UI", 18, "bold"),
            fg="#f8fafc",
            bg="#0f172a",
        ).pack(anchor="w")
        tk.Label(
            header,
            text="One-click setup & clean updater for the X++ compiler, native VM, 35 stdlibs, CLI (`x`), and file icons.",
            font=("Segoe UI", 10),
            fg="#94a3b8",
            bg="#0f172a",
        ).pack(anchor="w", pady=(2, 0))

        opts = tk.Frame(self, bg="#1e293b", padx=16, pady=12)
        opts.pack(fill="x", padx=20)

        self.var_vscode = tk.BooleanVar(value=True)
        tk.Checkbutton(
            opts,
            text="Install VS Code syntax highlighting, .xp file icons & Run button",
            variable=self.var_vscode,
            fg="#e2e8f0",
            bg="#1e293b",
            selectcolor="#0f172a",
            activebackground="#1e293b",
            activeforeground="#f8fafc",
            font=("Segoe UI", 10),
        ).pack(anchor="w")

        self.var_update = tk.BooleanVar(value=False)
        tk.Checkbutton(
            opts,
            text="Update Mode: remove old XPP folders & .xp files before installing (select .xp files to keep)",
            variable=self.var_update,
            fg="#38bdf8",
            bg="#1e293b",
            selectcolor="#0f172a",
            activebackground="#1e293b",
            activeforeground="#f8fafc",
            font=("Segoe UI", 10),
        ).pack(anchor="w", pady=(4, 0))

        controls = tk.Frame(self, bg="#0f172a", padx=20, pady=12)
        controls.pack(fill="x")

        self.install_btn = tk.Button(
            controls,
            text="Install X++ Now",
            command=self._start_install,
            font=("Segoe UI", 11, "bold"),
            bg="#0284c7",
            fg="#ffffff",
            activebackground="#0369a1",
            activeforeground="#ffffff",
            relief="flat",
            padx=20,
            pady=8,
            cursor="hand2",
        )
        self.install_btn.pack(side="left")

        self.test_btn = tk.Button(
            controls,
            text="Test Hello World",
            command=self._run_test,
            font=("Segoe UI", 10),
            bg="#334155",
            fg="#f8fafc",
            activebackground="#475569",
            activeforeground="#ffffff",
            relief="flat",
            padx=14,
            pady=8,
            state="disabled",
            cursor="hand2",
        )
        self.test_btn.pack(side="left", padx=(10, 0))

        self.status_lbl = tk.Label(
            controls,
            text="Ready to install",
            font=("Segoe UI", 10),
            fg="#94a3b8",
            bg="#0f172a",
        )
        self.status_lbl.pack(side="right")

        self.progress = ttk.Progressbar(self, mode="indeterminate")
        self.progress.pack(fill="x", padx=20, pady=(0, 10))

        log_frame = tk.Frame(self, bg="#020617", padx=2, pady=2)
        log_frame.pack(fill="both", expand=True, padx=20, pady=(0, 18))

        self.log_box = tk.Text(
            log_frame,
            bg="#020617",
            fg="#cbd5e1",
            font=("Consolas", 9.5),
            relief="flat",
            wrap="word",
            state="disabled",
        )
        scroll = tk.Scrollbar(log_frame, command=self.log_box.yview)
        self.log_box.configure(yscrollcommand=scroll.set)
        scroll.pack(side="right", fill="y")
        self.log_box.pack(side="left", fill="both", expand=True)

    def _append_log(self, text):
        self.log_box.configure(state="normal")
        self.log_box.insert("end", text)
        self.log_box.see("end")
        self.log_box.configure(state="disabled")

    def _drain_logs(self):
        while not self.log_queue.empty():
            kind, payload = self.log_queue.get_nowait()
            if kind == "log":
                self._append_log(payload)
            elif kind == "done":
                self.installing = False
                self.progress.stop()
                self.install_btn.configure(state="normal")
                if payload == 0:
                    self.status_lbl.configure(text="Installed!", fg="#34d399")
                    self.test_btn.configure(state="normal")
                    messagebox.showinfo("X++ Setup", "X++ v0.5.0 installed! Open a new terminal and run:\n\nx run examples/hello.xp")
                else:
                    self.status_lbl.configure(text=f"Finished with code {payload}", fg="#fb7185")
        self.after(80, self._drain_logs)

    def _ask_keep_xp_files(self, xp_files):
        """Show a checklist dialog letting the user pick which .xp files to keep."""
        if not xp_files:
            return []
        dlg = tk.Toplevel(self)
        dlg.title("Select .xp files to KEEP before update")
        dlg.geometry("560x400")
        dlg.configure(bg="#0f172a")
        dlg.transient(self)
        dlg.grab_set()

        tk.Label(
            dlg,
            text="Old XPP folders and unselected .xp files will be removed before installing v0.5.0.\nCheck any .xp files you want to KEEP:",
            font=("Segoe UI", 10),
            fg="#e2e8f0",
            bg="#0f172a",
            justify="left",
        ).pack(anchor="w", padx=16, pady=(14, 8))

        frame = tk.Frame(dlg, bg="#1e293b")
        frame.pack(fill="both", expand=True, padx=16, pady=4)
        canvas = tk.Canvas(frame, bg="#1e293b", highlightthickness=0)
        sb = tk.Scrollbar(frame, orient="vertical", command=canvas.yview)
        inner = tk.Frame(canvas, bg="#1e293b")
        inner.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
        canvas.create_window((0, 0), window=inner, anchor="nw")
        canvas.configure(yscrollcommand=sb.set)
        canvas.pack(side="left", fill="both", expand=True)
        sb.pack(side="right", fill="y")

        vars_list = []
        for f in xp_files:
            v = tk.BooleanVar(value=False)
            vars_list.append((f, v))
            tk.Checkbutton(
                inner, text=str(f), variable=v,
                fg="#cbd5e1", bg="#1e293b", selectcolor="#0f172a",
                activebackground="#1e293b", activeforeground="#ffffff",
                font=("Consolas", 9), anchor="w",
            ).pack(fill="x", padx=8, pady=2)

        result = {"confirmed": False, "kept": []}

        btns = tk.Frame(dlg, bg="#0f172a", pady=12)
        btns.pack(fill="x", padx=16)

        def _sel_all():
            for _, v in vars_list: v.set(True)
        def _sel_none():
            for _, v in vars_list: v.set(False)
        def _ok():
            result["confirmed"] = True
            result["kept"] = [str(f) for f, v in vars_list if v.get()]
            dlg.destroy()

        tk.Button(btns, text="Keep All", command=_sel_all, bg="#334155", fg="#fff", relief="flat", padx=10, pady=5).pack(side="left")
        tk.Button(btns, text="Keep None", command=_sel_none, bg="#334155", fg="#fff", relief="flat", padx=10, pady=5).pack(side="left", padx=8)
        tk.Button(btns, text="Confirm & Update", command=_ok, bg="#0284c7", fg="#fff", font=("Segoe UI", 10, "bold"), relief="flat", padx=14, pady=5).pack(side="right")

        self.wait_window(dlg)
        return result["kept"] if result["confirmed"] else None

    def _start_install(self):
        if self.installing:
            return

        do_update = self.var_update.get()
        kept_xp = []
        if do_update:
            sys.path.insert(0, str(ROOT / "tools"))
            import xpp_setup
            folders = xpp_setup.discover_xpp_folders()
            xp_files = xpp_setup.discover_xp_files(folders)
            if xp_files:
                chosen = self._ask_keep_xp_files(xp_files)
                if chosen is None:
                    return
                kept_xp = chosen

        self.installing = True
        self.install_btn.configure(state="disabled")
        self.test_btn.configure(state="disabled")
        self.status_lbl.configure(text="Installing...", fg="#38bdf8")
        self.progress.start(12)
        self._append_log("=== Starting X++ v0.5.0 Setup ===\n")

        use_vscode = self.var_vscode.get()

        def worker():
            try:
                if IS_FROZEN:
                    self.log_queue.put(("log", f"Extracting runtime to {ROOT}...\n"))
                    _sync_frozen_bundle()
                    sys.path.insert(0, str(ROOT / "tools"))
                    import xpp_setup
                    xpp_setup.ROOT = ROOT
                    xpp_setup.ICONS = ROOT / "icons"
                    xpp_setup.NATIVE = ROOT / "native"
                    xpp_setup.BUILD = ROOT / "build"
                    xpp_setup.VSCODE_EXT = ROOT / "vscode" / "xpp-vscode"

                    class _QueueWriter(io.TextIOBase):
                        def __init__(self, q): self.q = q
                        def write(self, s):
                            if s: self.q.put(("log", s))
                            return len(s)
                        def flush(self): pass

                    writer = _QueueWriter(self.log_queue)
                    old_argv = sys.argv
                    argv_new = ["xpp_setup.py", "--all", "--yes"]
                    if not use_vscode:
                        argv_new.append("--no-vscode")
                    if do_update:
                        argv_new.append("--update")
                        for kf in kept_xp:
                            argv_new.extend(["--keep", kf])
                    sys.argv = argv_new
                    try:
                        with contextlib.redirect_stdout(writer), contextlib.redirect_stderr(writer):
                            xpp_setup.main()
                        self.log_queue.put(("done", 0))
                    finally:
                        sys.argv = old_argv
                else:
                    cmd = [sys.executable, str(SETUP_PY), "--all", "--yes"]
                    if not use_vscode:
                        cmd.append("--no-vscode")
                    if do_update:
                        cmd.append("--update")
                        for kf in kept_xp:
                            cmd.extend(["--keep", kf])
                    proc = subprocess.Popen(
                        cmd,
                        cwd=str(ROOT),
                        stdout=subprocess.PIPE,
                        stderr=subprocess.STDOUT,
                        text=True,
                        bufsize=1,
                    )
                    for line in proc.stdout:
                        self.log_queue.put(("log", line))
                    proc.wait()
                    self.log_queue.put(("done", proc.returncode))
            except Exception as e:
                self.log_queue.put(("log", f"\n[Error] {e}\n"))
                self.log_queue.put(("done", 1))

        threading.Thread(target=worker, daemon=True).start()

    def _run_test(self):
        sys.path.insert(0, str(ROOT / "tools"))
        import xpp_setup
        py = xpp_setup._resolve_python_executable()
        env = os.environ.copy()
        env["PYTHONPATH"] = str(ROOT) + os.pathsep + env.get("PYTHONPATH", "")
        r = subprocess.run(
            [py, "-m", "xpp_core.cli", "run", str(ROOT / "examples" / "hello.xp")],
            cwd=str(ROOT),
            env=env,
            capture_output=True,
            text=True,
        )
        out = (r.stdout or "") + (r.stderr or "")
        self._append_log(f"\n=== Test Output (exit {r.returncode}) ===\n{out}\n")


if __name__ == "__main__":
    app = XppSetupGUI()
    app.mainloop()
