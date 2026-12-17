"""
Internal Windowing, Native Tk, and WebView RPC Bridge Runtime for X++ v0.5.0.
Used by XGUI, XWview, GraphiX, Xplotlib, GameX, Xanmin8, and Xin.
"""

import http.server
import json
import os
import queue
import shutil
import socketserver
import subprocess
import sys
import tempfile
import threading
import webbrowser


def has_display() -> bool:
    """Return True if a graphical desktop display is likely available."""
    if os.environ.get("XPP_HEADLESS") == "1":
        return False
    if os.name == "nt" or sys.platform == "darwin":
        return True
    return bool(os.environ.get("DISPLAY") or os.environ.get("WAYLAND_DISPLAY"))


def get_tk():
    """Return tkinter module if available and display exists, else None."""
    if not has_display():
        return None
    try:
        import tkinter as tk
        return tk
    except Exception:
        return None


def _find_app_browser():
    """Find a Chromium-based browser that supports --app= chromeless desktop windows."""
    candidates = []
    if os.name == "nt":
        for prog in (os.environ.get("PROGRAMFILES", ""), os.environ.get("PROGRAMFILES(X86)", ""), os.environ.get("LOCALAPPDATA", "")):
            if prog:
                candidates.extend([
                    os.path.join(prog, "Microsoft", "Edge", "Application", "msedge.exe"),
                    os.path.join(prog, "Google", "Chrome", "Application", "chrome.exe"),
                    os.path.join(prog, "BraveSoftware", "Brave-Browser", "Application", "brave.exe"),
                ])
    elif sys.platform == "darwin":
        candidates.extend([
            "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
            "/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge",
            "/Applications/Brave Browser.app/Contents/MacOS/Brave Browser",
        ])
    else:
        for name in ("google-chrome", "chromium", "chromium-browser", "microsoft-edge", "brave-browser"):
            p = shutil.which(name)
            if p:
                candidates.append(p)
    for c in candidates:
        if c and os.path.isfile(c):
            return c
    return None


class WebBridgeServer:
    """
    Lightweight localhost HTTP + JSON-RPC server enabling bidirectional
    JS <-> X++/Python communication in XWview and XGUI web windows.
    """

    def __init__(self, html="", title="X++ App", width=900, height=650, static_dir=None):
        self.html = html
        self.title = title
        self.width = width
        self.height = height
        self.static_dir = static_dir
        self.bindings = {}
        self.message_handlers = {}
        self.js_queue = queue.Queue()
        self.server = None
        self.port = None
        self.url = None
        self._thread = None
        self._proc = None

    def bind(self, name: str, fn):
        self.bindings[name] = fn

    def on_message(self, channel: str, fn):
        self.message_handlers.setdefault(channel, []).append(fn)

    def push_js(self, js_code: str):
        self.js_queue.put(js_code)

    def _inject_bridge(self, html_text: str) -> str:
        bridge_script = """
<script>
(function(){
  if (window.xpp) return;
  window.xpp = {
    call: async function(name, ...args) {
      const res = await fetch('/__xpp_rpc', {
        method: 'POST',
        headers: {'Content-Type': 'application/json'},
        body: JSON.stringify({name: name, args: args})
      });
      const data = await res.json();
      if (!data.ok) throw new Error(data.error || 'RPC error');
      return data.result;
    },
    emit: async function(channel, payload) {
      await fetch('/__xpp_msg', {
        method: 'POST',
        headers: {'Content-Type': 'application/json'},
        body: JSON.stringify({channel: channel, payload: payload})
      });
    }
  };
  setInterval(async function(){
    try {
      const r = await fetch('/__xpp_js');
      const d = await r.json();
      if (d && Array.isArray(d.scripts)) {
        for (const s of d.scripts) {
          try { (0, eval)(s); } catch (e) { console.error('[XPP JS]', e); }
        }
      }
    } catch (_) {}
  }, 250);
})();
</script>
"""
        if "</body>" in html_text:
            return html_text.replace("</body>", bridge_script + "\n</body>", 1)
        return html_text + bridge_script

    def start(self):
        if self.server is not None:
            return self.url

        parent = self

        class Handler(http.server.BaseHTTPRequestHandler):
            def do_GET(self):
                if self.path == "/__xpp_js":
                    scripts = []
                    while not parent.js_queue.empty():
                        try:
                            scripts.append(parent.js_queue.get_nowait())
                        except queue.Empty:
                            break
                    body = json.dumps({"scripts": scripts}).encode("utf-8")
                    self.send_response(200)
                    self.send_header("Content-Type", "application/json")
                    self.send_header("Cache-Control", "no-store")
                    self.end_headers()
                    self.wfile.write(body)
                    return

                if self.path in ("/", "/index.html"):
                    html_out = parent._inject_bridge(parent.html or "<html><body></body></html>")
                    raw = html_out.encode("utf-8")
                    self.send_response(200)
                    self.send_header("Content-Type", "text/html; charset=utf-8")
                    self.end_headers()
                    self.wfile.write(raw)
                    return

                if parent.static_dir:
                    rel = self.path.split("?")[0].lstrip("/")
                    target = os.path.abspath(os.path.join(parent.static_dir, rel))
                    if target.startswith(os.path.abspath(parent.static_dir)) and os.path.isfile(target):
                        with open(target, "rb") as f:
                            data = f.read()
                        self.send_response(200)
                        self.end_headers()
                        self.wfile.write(data)
                        return

                self.send_response(404)
                self.end_headers()
                self.wfile.write(b"Not Found")

            def do_POST(self):
                length = int(self.headers.get("Content-Length", 0))
                raw = self.rfile.read(length).decode("utf-8") if length else "{}"
                try:
                    data = json.loads(raw)
                except Exception:
                    data = {}

                if self.path == "/__xpp_rpc":
                    name = data.get("name", "")
                    args = data.get("args", [])
                    fn = parent.bindings.get(name)
                    if not fn:
                        out = {"ok": False, "error": f"Unknown binding '{name}'"}
                    else:
                        try:
                            res = fn(*args)
                            out = {"ok": True, "result": res}
                        except Exception as e:
                            out = {"ok": False, "error": str(e)}
                    self.send_response(200)
                    self.send_header("Content-Type", "application/json")
                    self.end_headers()
                    self.wfile.write(json.dumps(out, default=str).encode("utf-8"))
                    return

                if self.path == "/__xpp_msg":
                    ch = data.get("channel", "")
                    pl = data.get("payload")
                    for h in parent.message_handlers.get(ch, []):
                        try:
                            h(pl)
                        except Exception:
                            pass
                    self.send_response(200)
                    self.send_header("Content-Type", "application/json")
                    self.end_headers()
                    self.wfile.write(b'{"ok":true}')
                    return

                self.send_response(404)
                self.end_headers()

            def log_message(self, *args):
                pass

        class ThreadedServer(socketserver.ThreadingMixIn, http.server.HTTPServer):
            daemon_threads = True

        self.server = ThreadedServer(("127.0.0.1", 0), Handler)
        self.port = self.server.server_address[1]
        self.url = f"http://127.0.0.1:{self.port}/"
        self._thread = threading.Thread(target=self.server.serve_forever, daemon=True)
        self._thread.start()
        return self.url

    def open_window(self, target_url=None, blocking=False):
        url = target_url or self.start()
        if not has_display():
            return {"mode": "headless", "url": url}

        # 1. Try pywebview if installed
        try:
            import webview
            win = webview.create_window(self.title, url=url, width=self.width, height=self.height)
            for k, fn in self.bindings.items():
                win.expose(fn)
            if blocking:
                webview.start()
            return {"mode": "pywebview", "url": url}
        except Exception:
            pass

        # 2. Try Chrome / Edge --app= chromeless desktop window
        browser = _find_app_browser()
        if browser:
            try:
                user_data = tempfile.mkdtemp(prefix="xpp_app_")
                cmd = [
                    browser,
                    f"--app={url}",
                    f"--window-size={self.width},{self.height}",
                    f"--user-data-dir={user_data}",
                    "--no-first-run",
                ]
                self._proc = subprocess.Popen(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
                if blocking:
                    self._proc.wait()
                return {"mode": "app-window", "url": url, "browser": browser}
            except Exception:
                pass

        # 3. Fallback to default system browser
        try:
            webbrowser.open(url)
            return {"mode": "browser", "url": url}
        except Exception:
            return {"mode": "headless", "url": url}

    def stop(self):
        if self._proc and self._proc.poll() is None:
            try:
                self._proc.terminate()
            except Exception:
                pass
        if self.server:
            try:
                self.server.shutdown()
                self.server.server_close()
            except Exception:
                pass
            self.server = None


_PENDING_WINDOWS = []


def register_window(obj):
    """Register a visual window/canvas/figure/animation for auto-show at script end."""
    if obj is not None and obj not in _PENDING_WINDOWS:
        _PENDING_WINDOWS.append(obj)


def mark_shown(obj):
    """Mark a visual object as already shown so it is not auto-shown again."""
    try:
        setattr(obj, "_xpp_shown", True)
    except Exception:
        pass
    while obj in _PENDING_WINDOWS:
        _PENDING_WINDOWS.remove(obj)


def flush_pending_windows():
    """Automatically open any created but unshown GUI/plot/canvas/webview windows."""
    if os.environ.get("XPP_NO_AUTO_SHOW") == "1" or not has_display():
        _PENDING_WINDOWS.clear()
        return
    pending = list(_PENDING_WINDOWS)
    _PENDING_WINDOWS.clear()
    for obj in pending:
        if getattr(obj, "_xpp_shown", False):
            continue
        try:
            obj.show(blocking=True)
        except TypeError:
            try:
                obj.show()
            except Exception:
                pass
        except Exception:
            pass

