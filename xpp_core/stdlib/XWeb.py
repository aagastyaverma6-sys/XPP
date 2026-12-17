"""
XWeb - Web Creation & Full-Stack Development Module for X++
Generates semantic HTML, responsive modern CSS, reactive JS,
manages HTTP routes, and exports production-ready static sites.
"""

import http.server
import socketserver
import os
import json
from . import XModule

# ------------------------------------------------------------- HTML Builders
def tag(name, content="", **attrs):
    """Generates an HTML element with attributes and content."""
    attr_str = ""
    for k, v in attrs.items():
        k_clean = k.replace("_", "-")
        attr_str += f' {k_clean}="{v}"'
    if name in ("img", "input", "br", "hr", "meta", "link"):
        return f"<{name}{attr_str} />"
    if isinstance(content, list):
        content = "\n".join(str(c) for c in content)
    return f"<{name}{attr_str}>{content}</{name}>"

def div(content="", **attrs): return tag("div", content, **attrs)
def p(content="", **attrs): return tag("p", content, **attrs)
def span(content="", **attrs): return tag("span", content, **attrs)
def a(content="", href="#", **attrs): return tag("a", content, href=href, **attrs)
def button(content="", **attrs): return tag("button", content, **attrs)
def h1(content="", **attrs): return tag("h1", content, **attrs)
def h2(content="", **attrs): return tag("h2", content, **attrs)
def h3(content="", **attrs): return tag("h3", content, **attrs)
def h4(content="", **attrs): return tag("h4", content, **attrs)
def section(content="", **attrs): return tag("section", content, **attrs)
def nav(content="", **attrs): return tag("nav", content, **attrs)
def header(content="", **attrs): return tag("header", content, **attrs)
def footer(content="", **attrs): return tag("footer", content, **attrs)
def ul(items, **attrs): return tag("ul", "\n".join(tag("li", it) for it in items), **attrs)
def ol(items, **attrs): return tag("ol", "\n".join(tag("li", it) for it in items), **attrs)
def img(src, alt="", **attrs): return tag("img", src=src, alt=alt, **attrs)
def input_tag(type="text", placeholder="", **attrs): return tag("input", type=type, placeholder=placeholder, **attrs)


# -------------------------------------------------------------- CSS Builders
def style(rules: dict) -> str:
    """Converts a dictionary of CSS properties into an inline style string."""
    return "; ".join(f"{k.replace('_', '-')}: {v}" for k, v in rules.items())

def stylesheet(selectors: dict) -> str:
    """Converts a dictionary of selectors and rules into a complete CSS stylesheet."""
    lines = []
    for sel, rules in selectors.items():
        lines.append(f"{sel} {{")
        for prop, val in rules.items():
            lines.append(f"  {prop.replace('_', '-')}: {val};")
        lines.append("}\n")
    return "\n".join(lines)


# ---------------------------------------------------------- Full Page Layout
def page(title="X++ Web Page", body="", css="", js="", meta=None):
    """Assembles a full HTML5 document."""
    meta = meta or {}
    meta_tags = ['<meta charset="utf-8">', '<meta name="viewport" content="width=device-width, initial-scale=1.0">']
    for k, v in meta.items():
        meta_tags.append(f'<meta name="{k}" content="{v}">')

    css_block = f"<style>\n{css}\n</style>" if css else ""
    js_block = f"<script>\n{js}\n</script>" if js else ""

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  {"\n  ".join(meta_tags)}
  <title>{title}</title>
  {css_block}
</head>
<body>
{body}
{js_block}
</body>
</html>"""


# ------------------------------------------------------------- Web Server App
def json_response(data, status=200):
    return json.dumps(data, indent=2, default=str), status, {"Content-Type": "application/json"}


def redirect(location, status=302):
    return f"Redirecting to {location}", status, {"Location": location}


class WebApp:
    def __init__(self):
        self.routes = {}

    def route(self, path, handler, methods=("GET",)):
        for m in methods:
            self.routes[(m.upper(), path)] = handler
        if "GET" in [m.upper() for m in methods]:
            self.routes[path] = handler

    def get(self, path, handler):
        self.route(path, handler, methods=("GET",))

    def post(self, path, handler):
        self.route(path, handler, methods=("POST",))

    def put(self, path, handler):
        self.route(path, handler, methods=("PUT",))

    def delete(self, path, handler):
        self.route(path, handler, methods=("DELETE",))

    def render(self, path, method="GET"):
        handler = self.routes.get((method.upper(), path)) or self.routes.get(path)
        if handler:
            return handler()
        return "<h1>404 Not Found</h1>", 404

    def serve(self, host="127.0.0.1", port=8000, blocking=True):
        import threading
        app = self

        class AppHandler(http.server.BaseHTTPRequestHandler):
            def _dispatch(self, method):
                clean_path = self.path.split("?")[0]
                handler = app.routes.get((method, clean_path)) or app.routes.get(clean_path)
                if not handler:
                    self.send_response(404)
                    self.send_header("Content-Type", "text/html; charset=utf-8")
                    self.end_headers()
                    self.wfile.write(b"<h1>404 Not Found</h1>")
                    return
                res = handler()
                status = 200
                headers = {"Content-Type": "text/html; charset=utf-8"}
                if isinstance(res, tuple):
                    if len(res) == 3 and isinstance(res[0], int) and isinstance(res[1], dict):
                        status = res[0]
                        headers.update(res[1])
                        body = str(res[2])
                    else:
                        body = str(res[0])
                        status = int(res[1]) if len(res) > 1 and isinstance(res[1], (int, str)) else 200
                        if len(res) > 2 and isinstance(res[2], dict):
                            headers.update(res[2])
                elif isinstance(res, (dict, list)):
                    body = json.dumps(res, default=str)
                    headers["Content-Type"] = "application/json"
                else:
                    body = str(res)
                self.send_response(status)
                for k, v in headers.items():
                    self.send_header(k, v)
                self.end_headers()
                self.wfile.write(body.encode("utf-8"))

            def do_GET(self): self._dispatch("GET")
            def do_POST(self): self._dispatch("POST")
            def do_PUT(self): self._dispatch("PUT")
            def do_DELETE(self): self._dispatch("DELETE")
            def log_message(self, *args): pass

        class ThreadedHTTP(socketserver.ThreadingMixIn, http.server.HTTPServer):
            daemon_threads = True

        srv = ThreadedHTTP((host, port), AppHandler)
        print(f"[XWeb] Serving on http://{host}:{srv.server_address[1]}/")
        if blocking:
            try:
                srv.serve_forever()
            except KeyboardInterrupt:
                srv.shutdown()
        else:
            t = threading.Thread(target=srv.serve_forever, daemon=True)
            t.start()
        return srv

    def export_static(self, output_dir="dist"):
        os.makedirs(output_dir, exist_ok=True)
        for key, handler in self.routes.items():
            path = key[1] if isinstance(key, tuple) else key
            filename = "index.html" if path in ("/", "") else path.strip("/") + ".html"
            filepath = os.path.join(output_dir, filename)
            os.makedirs(os.path.dirname(filepath), exist_ok=True)
            content = handler()
            if isinstance(content, tuple):
                content = content[0]
            with open(filepath, "w", encoding="utf-8") as f:
                f.write(content if isinstance(content, str) else str(content))
        print(f"[XWeb] Static site exported to '{output_dir}/'")



def table(headers, rows, **attrs):
    """Generates an HTML table from header labels and row arrays."""
    th_cells = "".join(f"<th style='padding:8px 12px;border-bottom:2px solid #444;text-align:left;'>{h}</th>" for h in headers)
    thead = f"<thead><tr>{th_cells}</tr></thead>"
    tbody_rows = []
    for r in rows:
        td_cells = "".join(f"<td style='padding:8px 12px;border-bottom:1px solid #333;'>{c}</td>" for c in r)
        tbody_rows.append(f"<tr>{td_cells}</tr>")
    tbody = f"<tbody>{''.join(tbody_rows)}</tbody>"
    return tag("table", f"{thead}\n{tbody}", style="border-collapse:collapse;width:100%;", **attrs)

def form(action="#", method="POST", fields=None, submit_text="Submit", **attrs):
    """Generates an HTML form with input fields and a submit button."""
    fields = fields or []
    inputs = []
    for fld in fields:
        name = fld.get("name", "field")
        label = fld.get("label", name.capitalize())
        ftype = fld.get("type", "text")
        val = fld.get("value", "")
        inputs.append(
            f"<div style='margin-bottom:12px;'>"
            f"<label style='display:block;margin-bottom:4px;font-weight:600;'>{label}</label>"
            f"<input type='{ftype}' name='{name}' value='{val}' style='width:100%;padding:8px;border-radius:4px;border:1px solid #555;box-sizing:border-box;' />"
            f"</div>"
        )
    btn = f"<button type='submit' style='padding:8px 16px;background:#3b82f6;color:#fff;border:none;border-radius:4px;cursor:pointer;'>{submit_text}</button>"
    return tag("form", f"{''.join(inputs)}\n{btn}", action=action, method=method, **attrs)

def badge(text, color="#3b82f6", bg="rgba(59,130,246,0.15)"):
    """Renders a pill badge element."""
    return f"<span style='display:inline-block;padding:2px 8px;font-size:0.75rem;font-weight:600;color:{color};background:{bg};border-radius:9999px;border:1px solid {color}33;'>{text}</span>"

def alert(message, kind="info"):
    """Renders an alert box with themed styling."""
    pal = {
        "info": ("#38bdf8", "rgba(56,189,248,0.1)"),
        "success": ("#34d399", "rgba(52,211,153,0.1)"),
        "warning": ("#fbbf24", "rgba(251,191,36,0.1)"),
        "error": ("#f87171", "rgba(248,113,113,0.1)")
    }
    fg, bg = pal.get(kind, pal["info"])
    return f"<div style='padding:12px 16px;border-left:4px solid {fg};background:{bg};color:#f1f5f9;border-radius:4px;margin:8px 0;'>{message}</div>"

def modal(modal_id, title, content):
    """Renders a responsive modal structure."""
    return f"""<div id="{modal_id}" class="xweb-modal" style="display:none;position:fixed;inset:0;background:rgba(0,0,0,0.7);backdrop-filter:blur(4px);z-index:9999;align-items:center;justify-content:center;">
  <div style="background:#1e293b;color:#f8fafc;padding:24px;border-radius:12px;max-width:500px;width:90%;border:1px solid #334155;box-shadow:0 20px 25px -5px rgba(0,0,0,0.5);">
    <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:12px;">
      <h3 style="margin:0;">{title}</h3>
      <button onclick="document.getElementById('{modal_id}').style.display='none'" style="background:none;border:none;color:#94a3b8;font-size:1.2rem;cursor:pointer;">&times;</button>
    </div>
    <div>{content}</div>
  </div>
</div>"""

def navbar(brand, links):
    """Renders a modern top navigation bar."""
    link_items = "".join(f"<a href='{l.get('href', '#')}' style='color:#cbd5e1;text-decoration:none;margin-left:16px;'>{l.get('text', '')}</a>" for l in links)
    return f"""<nav style="display:flex;justify-content:space-between;align-items:center;padding:12px 24px;background:#0f172a;border-bottom:1px solid #1e293b;">
  <div style="font-weight:700;font-size:1.1rem;color:#38bdf8;">{brand}</div>
  <div>{link_items}</div>
</nav>"""

def grid(items, cols=3, gap=16):
    """Renders a CSS grid container."""
    item_html = "".join(f"<div>{it}</div>" for it in items)
    return f"<div style='display:grid;grid-template-columns:repeat({cols}, minmax(0, 1fr));gap:{gap}px;'>{item_html}</div>"

def sanitize_html(raw_html: str) -> str:
    """Escapes dangerous characters to prevent XSS."""
    return (raw_html.replace("&", "&amp;")
                    .replace("<", "&lt;")
                    .replace(">", "&gt;")
                    .replace('"', "&quot;")
                    .replace("'", "&#x27;"))

def json_response(data, status=200):
    """Creates a JSON payload string and content-type metadata."""
    return json.dumps(data), {"Content-Type": "application/json", "Status": status}



def card(title, content, btn_text="Action"):
    return f"""<div class="card" style="border:1px solid #333;border-radius:8px;padding:16px;margin:8px;">
  <h3>{title}</h3>
  <p>{content}</p>
  <button style="padding:6px 12px;background:#0066cc;color:#fff;border:none;border-radius:4px;">{btn_text}</button>
</div>"""

def dashboard(title, metrics):
    cards = []
    for m in metrics:
        cards.append(f"""<div style="background:#222;color:#eee;padding:12px;border-radius:6px;margin:4px;">
  <strong>{m.get('label', '')}</strong>: {m.get('value', '')}
</div>""")
    return page(title, f"<h1>{title}</h1>\n" + "\n".join(cards))

def app():
    return WebApp()

# --- v0.5.0 Level-Up: Parameterized Router, SSE, Markdown-to-HTML & Cookies ---
class Router:
    """Lightweight pattern router supporting /users/:id params."""
    def __init__(self):
        self.routes = []

    def add(self, method, pattern, handler):
        import re as _re
        regex = _re.sub(r":([a-zA-Z_]\w*)", r"(?P<\1>[^/]+)", pattern)
        self.routes.append((method.upper(), _re.compile(f"^{regex}$"), handler))

    def get(self, pattern, handler): self.add("GET", pattern, handler)
    def post(self, pattern, handler): self.add("POST", pattern, handler)

    def resolve(self, method, path):
        m_up = method.upper()
        for meth, rx, handler in self.routes:
            if meth == m_up:
                match = rx.match(path)
                if match:
                    return handler, match.groupdict()
        return None, {}

def sse_event(data, event=None, event_id=None):
    lines = []
    if event_id is not None: lines.append(f"id: {event_id}")
    if event is not None: lines.append(f"event: {event}")
    payload = json.dumps(data) if isinstance(data, (dict, list)) else str(data)
    for ln in payload.splitlines():
        lines.append(f"data: {ln}")
    return "\n".join(lines) + "\n\n"

def markdown_to_html(md_text):
    import re as _re
    s = str(md_text)
    s = _re.sub(r"^### (.*)$", r"<h3>\1</h3>", s, flags=_re.M)
    s = _re.sub(r"^## (.*)$", r"<h2>\1</h2>", s, flags=_re.M)
    s = _re.sub(r"^# (.*)$", r"<h1>\1</h1>", s, flags=_re.M)
    s = _re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", s)
    s = _re.sub(r"\*(.+?)\*", r"<em>\1</em>", s)
    s = _re.sub(r"`([^`]+)`", r"<code>\1</code>", s)
    s = _re.sub(r"^- (.*)$", r"<li>\1</li>", s, flags=_re.M)
    return s

def cookie_header(name, value, max_age=3600, path="/", http_only=True):
    parts = [f"{name}={value}", f"Max-Age={int(max_age)}", f"Path={path}"]
    if http_only:
        parts.append("HttpOnly")
    return "; ".join(parts)

EXPORT = XModule(
    "XWeb",
    tag=tag, div=div, p=p, span=span, a=a, button=button,
    h1=h1, h2=h2, h3=h3, h4=h4, section=section, nav=nav, header=header, footer=footer,
    ul=ul, ol=ol, img=img, input_tag=input_tag,
    style=style, stylesheet=stylesheet, page=page, card=card, dashboard=dashboard, app=app, WebApp=WebApp,
    Router=Router, sse_event=sse_event, markdown_to_html=markdown_to_html, cookie_header=cookie_header,
    table=table, form=form, badge=badge, alert=alert, modal=modal, navbar=navbar, grid=grid,
    sanitize_html=sanitize_html, json_response=json_response, redirect=redirect
)

