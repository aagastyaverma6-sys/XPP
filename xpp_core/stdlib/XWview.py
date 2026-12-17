"""
XWview - Real Native WebView & Embedded Web Display Library for X++ (v0.5.0)
Launches native pywebview or chromeless Edge/Chrome --app windows backed by a
live localhost HTTP + JSON-RPC bridge for bidirectional JS <-> X++ calls.
"""

from . import XModule
from ._win_runtime import WebBridgeServer, register_window, mark_shown

try:
    import webview as _webview
except Exception:
    _webview = None


class WebViewWindow:
    def __init__(self, title="X++ Web View", width=800, height=600, url=None, html=None):
        self.title = title
        self.width = width
        self.height = height
        self.url = url
        self.html = html
        self.bound_functions = {}
        self._bindings = self.bound_functions
        self._message_handlers = {}
        self.is_open = False
        self._server = None
        self.active_url = url
        register_window(self)

    def load_url(self, url):
        self.url = url
        self.html = None
        self.active_url = url
        return self

    def load_html(self, html):
        self.html = html
        self.url = None
        if self._server:
            self._server.html = html
        return self

    def bind(self, name, handler):
        self.bound_functions[name] = handler
        if self._server:
            self._server.bind(name, handler)
        return self

    def on_message(self, channel, handler):
        self._message_handlers.setdefault(channel, []).append(handler)
        if self._server:
            self._server.on_message(channel, handler)
        return self

    def __getitem__(self, item):
        if hasattr(self, item):
            return getattr(self, item)
        raise KeyError(item)

    def execute_js(self, js_code):
        if self._server:
            self._server.push_js(js_code)
            return True
        return False

    def serve_dir(self, directory):
        if self._server is None:
            self._server = WebBridgeServer(html=self.html or "", title=self.title, width=self.width, height=self.height, static_dir=directory)
        else:
            self._server.static_dir = directory
        return self

    def show(self, blocking=False):
        mark_shown(self)
        self.is_open = True
        if self.url and not self.html and not self.bound_functions:
            srv = WebBridgeServer(title=self.title, width=self.width, height=self.height)
            self._server = srv
            info = srv.open_window(target_url=self.url, blocking=blocking)
            self.active_url = self.url
            print(f"[XWview] '{self.title}' ({self.width}x{self.height}) -> {info['mode']} at {self.url}")
            return self

        if self._server is None:
            self._server = WebBridgeServer(
                html=self.html or "<html><body><h1>X++ WebView</h1></body></html>",
                title=self.title,
                width=self.width,
                height=self.height,
            )
        else:
            self._server.html = self.html or self._server.html
            self._server.title = self.title
            self._server.width = self.width
            self._server.height = self.height

        for k, fn in self.bound_functions.items():
            self._server.bind(k, fn)
        for ch, handlers in self._message_handlers.items():
            for h in handlers:
                self._server.on_message(ch, h)

        info = self._server.open_window(blocking=blocking)
        self.active_url = info.get("url")
        print(f"[XWview] '{self.title}' ({self.width}x{self.height}) -> {info['mode']} at {self.active_url}")
        return self

    def close(self):
        self.is_open = False
        if self._server:
            self._server.stop()
            self._server = None
        print(f"[XWview] Closed window '{self.title}'")


def create_window(title="X++ Web View", width=800, height=600, content="", is_url=False):
    win = WebViewWindow(title=title, width=width, height=height)
    if is_url or content.startswith("http://") or content.startswith("https://"):
        win.load_url(content)
    else:
        win.load_html(content)
    return win


def load_html(w, html):
    if hasattr(w, "load_html"):
        w.load_html(html)
    return w


def load_url(w, url):
    if hasattr(w, "load_url"):
        w.load_url(url)
    return w


def inject_js(w, js_code):
    ok = w.execute_js(js_code) if hasattr(w, "execute_js") else False
    return {"status": "ok" if ok else "queued", "code": js_code}


def open_browser(url):
    import webbrowser
    return webbrowser.open(url)


def set_title(w, title):
    if hasattr(w, "title"):
        w.title = str(title)
    return w


def set_size(w, width, height):
    if hasattr(w, "width"):
        w.width = int(width)
    if hasattr(w, "height"):
        w.height = int(height)
    return w


def bind_function(w, name, fn):
    if hasattr(w, "bind"):
        w.bind(name, fn)
    return w


def glass_shell(title, body_html):
    return (
        f"<!doctype html><html><head><meta charset='utf-8'><title>{title}</title>"
        f"<style>body{{margin:0;min-height:100vh;display:grid;place-items:center;background:#070b14;color:#f8fafc;font-family:system-ui}}"
        f".glass{{padding:28px;border-radius:20px;background:rgba(255,255,255,0.08);border:1px solid rgba(255,255,255,0.16);backdrop-filter:blur(18px)}}</style></head>"
        f"<body><div class='glass'>{body_html}</div></body></html>"
    )


EXPORT = XModule(
    "XWview",
    WebViewWindow=WebViewWindow,
    create_window=create_window,
    open_browser=open_browser,
    load_html=load_html,
    load_url=load_url,
    inject_js=inject_js,
    set_title=set_title,
    set_size=set_size,
    bind_function=bind_function,
    glass_shell=glass_shell,
)
