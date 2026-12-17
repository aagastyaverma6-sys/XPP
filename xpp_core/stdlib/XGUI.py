"""
XGUI - Next-Generation Native & Web GUI Architecture for X++ Apps (v0.5.0)
Supports real native desktop windows (tkinter) AND chromeless WebView app windows
with live X++ callback bindings, reactive State, glassmorphism, neo-brutalism,
cyberpunk, and modern-dark themes.
"""

import html as _html
import os
from . import XModule
from ._win_runtime import WebBridgeServer, get_tk, register_window, mark_shown

try:
    import tkinter as _tk
    from tkinter import ttk as _ttk
except Exception:
    _tk = None
    _ttk = None

THEMES = {
    "modern-dark": """
        body { background: #0f172a; color: #f8fafc; font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif; margin: 0; padding: 24px; }
        .xgui-card { background: #1e293b; border: 1px solid #334155; border-radius: 12px; padding: 20px; box-shadow: 0 10px 25px -5px rgba(0,0,0,0.3); margin-bottom: 16px; }
        .xgui-button, .xgui-btn { background: #3b82f6; color: white; border: none; border-radius: 8px; padding: 10px 20px; font-weight: 600; cursor: pointer; transition: all 0.2s; }
        .xgui-button:hover, .xgui-btn:hover { background: #2563eb; transform: translateY(-1px); }
        .xgui-input { background: #0f172a; border: 1px solid #475569; color: #f8fafc; border-radius: 8px; padding: 10px 14px; width: 100%; box-sizing: border-box; }
        .xgui-input:focus { outline: none; border-color: #3b82f6; }
    """,
    "glassmorphism": """
        body { background: linear-gradient(135deg, #0f172a 0%, #312e81 50%, #581c87 100%); color: #ffffff; font-family: system-ui, sans-serif; margin: 0; padding: 32px; min-height: 100vh; }
        .xgui-card { background: rgba(255, 255, 255, 0.12); backdrop-filter: blur(16px); -webkit-backdrop-filter: blur(16px); border: 1px solid rgba(255, 255, 255, 0.22); border-radius: 16px; padding: 24px; box-shadow: 0 8px 32px 0 rgba(15, 23, 42, 0.45); margin-bottom: 20px; }
        .xgui-button, .xgui-btn { background: rgba(255, 255, 255, 0.22); backdrop-filter: blur(4px); color: white; border: 1px solid rgba(255, 255, 255, 0.35); border-radius: 10px; padding: 12px 24px; font-weight: bold; cursor: pointer; transition: 0.2s; }
        .xgui-button:hover, .xgui-btn:hover { background: rgba(255, 255, 255, 0.36); }
        .xgui-input { background: rgba(255, 255, 255, 0.1); border: 1px solid rgba(255, 255, 255, 0.3); color: white; border-radius: 10px; padding: 12px 16px; width: 100%; box-sizing: border-box; }
    """,
    "neo-brutalism": """
        body { background: #fef08a; color: #000000; font-family: 'Courier New', monospace; margin: 0; padding: 24px; }
        .xgui-card { background: #ffffff; border: 3px solid #000000; box-shadow: 5px 5px 0px #000000; border-radius: 0px; padding: 20px; margin-bottom: 20px; }
        .xgui-button, .xgui-btn { background: #a855f7; color: white; border: 3px solid #000000; box-shadow: 4px 4px 0px #000000; font-weight: 900; padding: 12px 20px; cursor: pointer; }
        .xgui-button:hover, .xgui-btn:hover { transform: translate(-2px, -2px); box-shadow: 6px 6px 0px #000000; }
        .xgui-input { background: #ffffff; border: 3px solid #000000; padding: 10px 14px; width: 100%; font-weight: bold; box-sizing: border-box; }
    """,
    "cyberpunk": """
        body { background: #050510; color: #e2e8f0; font-family: 'Segoe UI', system-ui, sans-serif; margin: 0; padding: 24px; }
        .xgui-card { background: #0b0f1e; border: 1px solid #22d3ee; border-radius: 10px; padding: 20px; box-shadow: 0 0 20px rgba(34,211,238,0.14); margin-bottom: 16px; }
        .xgui-button, .xgui-btn { background: linear-gradient(90deg, #06b6d4, #ec4899); color: #fff; border: none; border-radius: 8px; padding: 10px 20px; font-weight: 700; cursor: pointer; }
        .xgui-input { background: #070b14; border: 1px solid #a855f7; color: #f8fafc; border-radius: 8px; padding: 10px 14px; width: 100%; box-sizing: border-box; }
    """,
}

_TK_PALETTES = {
    "modern-dark": {"bg": "#0f172a", "card": "#1e293b", "fg": "#f8fafc", "muted": "#94a3b8", "accent": "#3b82f6", "border": "#334155", "input": "#0b1120"},
    "glassmorphism": {"bg": "#1e1b4b", "card": "#312e81", "fg": "#ffffff", "muted": "#c7d2fe", "accent": "#818cf8", "border": "#6366f1", "input": "#1e1b4b"},
    "neo-brutalism": {"bg": "#fef08a", "card": "#ffffff", "fg": "#000000", "muted": "#334155", "accent": "#a855f7", "border": "#000000", "input": "#ffffff"},
    "cyberpunk": {"bg": "#050510", "card": "#0b0f1e", "fg": "#e2e8f0", "muted": "#22d3ee", "accent": "#ec4899", "border": "#22d3ee", "input": "#070b14"},
}


class State:
    """Reactive observable state value for XGUI components."""
    def __init__(self, initial=None):
        self._value = initial
        self._listeners = []

    @property
    def value(self):
        return self._value

    @value.setter
    def value(self, v):
        self._value = v
        for fn in list(self._listeners):
            try:
                fn(v)
            except Exception:
                pass

    def get(self):
        return self._value

    def set(self, v):
        self.value = v
        return v

    def subscribe(self, fn):
        self._listeners.append(fn)
        return self

    def __str__(self):
        return str(self._value)


_UNATTACHED_COMPONENTS = []


class Component:
    def __init__(self, html_gen, meta=None, tk_builder=None, callbacks=None):
        self.html_gen = html_gen
        self.meta = meta or {}
        self.tk_builder = tk_builder
        self.callbacks = callbacks or {}
        _UNATTACHED_COMPONENTS.append(self)

    def __getitem__(self, item):
        if item in self.meta:
            return self.meta[item]
        if hasattr(self, item):
            return getattr(self, item)
        raise KeyError(item)

    def to_html(self):
        return self.html_gen()


class GUIWindow:
    def __init__(self, title="XGUI Application", width=900, height=650, theme="modern-dark"):
        self.title = title
        self.width = width
        self.height = height
        self.theme = theme
        self.components = []
        self.custom_css_rules = ""
        self.injected_js_code = ""
        self.state = {}
        self._server = None
        self._tk_root = None
        register_window(self)

    def add(self, comp):
        self.components.append(comp)
        if comp in _UNATTACHED_COMPONENTS:
            _UNATTACHED_COMPONENTS.remove(comp)
        return self

    def style(self, css):
        self.custom_css_rules += "\n" + css
        return self

    def inject_js(self, js):
        self.injected_js_code += "\n" + js
        if self._server:
            self._server.push_js(js)
        return self

    def set_theme(self, theme_name):
        if theme_name in THEMES:
            self.theme = theme_name
        return self

    def _collect_callbacks(self):
        cbs = {}
        for idx, c in enumerate(self.components):
            if isinstance(c, Component):
                for k, fn in c.callbacks.items():
                    cbs[f"{idx}_{k}"] = fn
        return cbs

    def render_html(self):
        theme_css = THEMES.get(self.theme, THEMES["modern-dark"])
        body_content = "\n".join(c.to_html() if hasattr(c, "to_html") else str(c) for c in self.components)
        return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <title>{_html.escape(str(self.title))}</title>
  <style>
    {theme_css}
    {self.custom_css_rules}
  </style>
</head>
<body>
  <div style="max-width: {self.width}px; margin: 0 auto;">
    {body_content}
  </div>
  <script>
    {self.injected_js_code}
  </script>
</body>
</html>"""

    def _show_native_tk(self, blocking=True):
        tk = get_tk()
        if tk is None:
            return False
        pal = _TK_PALETTES.get(self.theme, _TK_PALETTES["modern-dark"])
        root = tk.Tk()
        self._tk_root = root
        root.title(self.title)
        root.geometry(f"{self.width}x{self.height}")
        root.configure(bg=pal["bg"])

        # Scrollable container
        canvas = tk.Canvas(root, bg=pal["bg"], highlightthickness=0)
        sb = tk.Scrollbar(root, orient="vertical", command=canvas.yview)
        container = tk.Frame(canvas, bg=pal["bg"], padx=20, pady=20)
        container.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
        win_id = canvas.create_window((0, 0), window=container, anchor="nw")
        canvas.bind("<Configure>", lambda e: canvas.itemconfigure(win_id, width=e.width))
        canvas.configure(yscrollcommand=sb.set)
        canvas.pack(side="left", fill="both", expand=True)
        sb.pack(side="right", fill="y")

        for comp in self.components:
            _render_tk_component(tk, container, comp, pal)

        if blocking:
            root.mainloop()
        else:
            root.update()
        return True

    def show(self, mode="auto", blocking=True):
        if mode == "native" or (mode == "auto" and not self.injected_js_code and get_tk() is not None):
            if self._show_native_tk(blocking=blocking):
                print(f"[XGUI] Native window '{self.title}' launched ({self.width}x{self.height}, theme: {self.theme})")
                return self

        html = self.render_html()
        self._server = WebBridgeServer(html=html, title=self.title, width=self.width, height=self.height)
        for name, fn in self._collect_callbacks().items():
            self._server.bind(name, fn)
        info = self._server.open_window(blocking=blocking)
        print(f"[XGUI] Window '{self.title}' launched via {info['mode']} ({info['url']})")
        return self

    def close(self):
        if self._tk_root is not None:
            try:
                self._tk_root.destroy()
            except Exception:
                pass
            self._tk_root = None
        if self._server is not None:
            self._server.stop()
            self._server = None

    def __getitem__(self, item):
        if hasattr(self, item):
            return getattr(self, item)
        raise KeyError(item)


def _render_tk_component(tk, parent, comp, pal):
    if isinstance(comp, Component) and comp.tk_builder:
        return comp.tk_builder(tk, parent, pal)
    lbl = tk.Label(parent, text=str(comp), bg=pal["bg"], fg=pal["fg"], font=("Segoe UI", 10), anchor="w", justify="left")
    lbl.pack(fill="x", pady=4)
    return lbl


def window(title="XGUI App", width=900, height=650, theme="modern-dark"):
    return GUIWindow(title, width, height, theme)


def heading(text, level=1):
    sizes = {1: 24, 2: 20, 3: 16}
    px = sizes.get(level, 16)
    def _tk(tk, parent, pal):
        w = tk.Label(parent, text=str(text), bg=parent["bg"], fg=pal["fg"], font=("Segoe UI", px - 4, "bold"), anchor="w")
        w.pack(fill="x", pady=(6, 4))
        return w
    return Component(lambda: f"<h{level} style='margin:8px 0'>{text}</h{level}>", {"text": text}, tk_builder=_tk)


def label(text, muted=False):
    def _tk(tk, parent, pal):
        w = tk.Label(parent, text=str(text), bg=parent["bg"], fg=pal["muted"] if muted else pal["fg"], font=("Segoe UI", 10), anchor="w", justify="left")
        w.pack(fill="x", pady=2)
        return w
    color = "opacity:0.72;" if muted else ""
    return Component(lambda: f"<div style='margin:4px 0;{color}'>{text}</div>", {"text": text}, tk_builder=_tk)


def divider():
    def _tk(tk, parent, pal):
        w = tk.Frame(parent, height=1, bg=pal["border"])
        w.pack(fill="x", pady=8)
        return w
    return Component(lambda: "<hr style='border:none;border-top:1px solid rgba(148,163,184,0.25);margin:12px 0;'/>", tk_builder=_tk)


def card(title="", content="", actions=None):
    def _render():
        act_html = actions.to_html() if hasattr(actions, "to_html") else actions
        act_str = f"<div style='margin-top:16px;'>{act_html}</div>" if actions else ""
        t_str = f"<h2 style='margin-top:0;font-size:1.4rem;'>{title}</h2>" if title else ""
        cnt_html = content.to_html() if hasattr(content, "to_html") else content
        return f"<div class='xgui-card'>{t_str}<div>{cnt_html}</div>{act_str}</div>"

    def _tk(tk, parent, pal):
        frame = tk.Frame(parent, bg=pal["card"], padx=16, pady=14, highlightbackground=pal["border"], highlightthickness=1)
        frame.pack(fill="x", pady=8)
        if title:
            tk.Label(frame, text=str(title), bg=pal["card"], fg=pal["fg"], font=("Segoe UI", 13, "bold"), anchor="w").pack(fill="x", pady=(0, 6))
        if isinstance(content, Component):
            _render_tk_component(tk, frame, content, pal)
        elif content:
            tk.Label(frame, text=str(content), bg=pal["card"], fg=pal["fg"], font=("Segoe UI", 10), anchor="w", justify="left", wraplength=760).pack(fill="x")
        if actions:
            act_box = tk.Frame(frame, bg=pal["card"])
            act_box.pack(fill="x", pady=(10, 0))
            if isinstance(actions, Component):
                _render_tk_component(tk, act_box, actions, pal)
            else:
                tk.Label(act_box, text=str(actions), bg=pal["card"], fg=pal["fg"]).pack(anchor="w")
        return frame

    return Component(_render, {"title": title}, tk_builder=_tk)


_CB_COUNTER = 0


def button(label_text, onclick=""):
    global _CB_COUNTER
    _CB_COUNTER += 1
    cb_id = f"btn_{_CB_COUNTER}"
    cbs = {}
    if callable(onclick):
        cbs[cb_id] = onclick
        click_attr = f' onclick="window.xpp && window.xpp.call(\'{cb_id}\')"'
    elif onclick:
        click_attr = f' onclick="{onclick}"'
    else:
        click_attr = ""

    def _tk(tk, parent, pal):
        cmd = onclick if callable(onclick) else None
        btn = tk.Button(
            parent, text=str(label_text), command=cmd,
            bg=pal["accent"], fg="#ffffff", activebackground=pal["accent"], activeforeground="#ffffff",
            relief="flat", padx=14, pady=6, font=("Segoe UI", 10, "bold"), cursor="hand2"
        )
        btn.pack(anchor="w", pady=4)
        return btn

    return Component(lambda: f"<button class='xgui-button'{click_attr}>{label_text}</button>", {"label": label_text}, tk_builder=_tk, callbacks=cbs)


def text_input(placeholder="", value="", id=None, onchange=None):
    id_attr = f' id="{id}"' if id else ""
    val_attr = f' value="{value}"' if value else ""

    def _tk(tk, parent, pal):
        var = tk.StringVar(value=str(value))
        ent = tk.Entry(parent, textvariable=var, bg=pal["input"], fg=pal["fg"], insertbackground=pal["fg"], relief="solid", bd=1, font=("Segoe UI", 10))
        ent.pack(fill="x", pady=4)
        if callable(onchange):
            var.trace_add("write", lambda *_: onchange(var.get()))
        return ent

    return Component(
        lambda: f"<input type='text' class='xgui-input' placeholder='{placeholder}'{val_attr}{id_attr} />",
        {"label": placeholder, "value": value},
        tk_builder=_tk,
    )


def input_field(label_text="Input", input_type="text", onchange=None):
    def _tk(tk, parent, pal):
        box = tk.Frame(parent, bg=parent["bg"])
        box.pack(fill="x", pady=4)
        tk.Label(box, text=str(label_text), bg=parent["bg"], fg=pal["muted"], font=("Segoe UI", 9), anchor="w").pack(fill="x")
        show_char = "*" if input_type == "password" else ""
        var = tk.StringVar()
        ent = tk.Entry(box, textvariable=var, show=show_char, bg=pal["input"], fg=pal["fg"], insertbackground=pal["fg"], relief="solid", bd=1, font=("Segoe UI", 10))
        ent.pack(fill="x", pady=(2, 0))
        if callable(onchange):
            var.trace_add("write", lambda *_: onchange(var.get()))
        return box

    return Component(lambda: f"<input type='{input_type}' class='xgui-input' placeholder='{label_text}' />", {"label": label_text, "type": input_type}, tk_builder=_tk)


def slider(label_text="Slider", min_val=0, max_val=100, value=50, oninput=""):
    inp_attr = f' oninput="{oninput}"' if isinstance(oninput, str) and oninput else ""

    def _tk(tk, parent, pal):
        box = tk.Frame(parent, bg=parent["bg"])
        box.pack(fill="x", pady=4)
        tk.Label(box, text=str(label_text), bg=parent["bg"], fg=pal["fg"], font=("Segoe UI", 9), anchor="w").pack(fill="x")
        sc = tk.Scale(box, from_=min_val, to=max_val, orient="horizontal", bg=parent["bg"], fg=pal["fg"], highlightthickness=0, troughcolor=pal["input"], command=oninput if callable(oninput) else None)
        sc.set(value)
        sc.pack(fill="x")
        return box

    return Component(
        lambda: f"<input type='range' min='{min_val}' max='{max_val}' value='{value}'{inp_attr} style='width:100%;cursor:pointer;' />",
        {"label": label_text, "value": value, "min": min_val, "max": max_val},
        tk_builder=_tk,
    )


def row(children):
    def _tk(tk, parent, pal):
        fr = tk.Frame(parent, bg=parent["bg"])
        fr.pack(fill="x", pady=4)
        for c in children:
            sub = tk.Frame(fr, bg=parent["bg"])
            sub.pack(side="left", padx=(0, 10))
            _render_tk_component(tk, sub, c, pal)
        return fr

    return Component(lambda: f"<div style='display:flex;gap:16px;align-items:center;'>{''.join(c.to_html() if hasattr(c, 'to_html') else str(c) for c in children)}</div>", tk_builder=_tk)


def col(children):
    def _tk(tk, parent, pal):
        fr = tk.Frame(parent, bg=parent["bg"])
        fr.pack(fill="x", pady=4)
        for c in children:
            _render_tk_component(tk, fr, c, pal)
        return fr

    return Component(lambda: f"<div style='display:flex;flex-direction:column;gap:16px;'>{''.join(c.to_html() if hasattr(c, 'to_html') else str(c) for c in children)}</div>", tk_builder=_tk)


def checkbox(label_text="Option", checked=False, id=None, onchange=""):
    chk = " checked" if checked else ""
    id_attr = f' id="{id}"' if id else ""
    oc_attr = f' onchange="{onchange}"' if isinstance(onchange, str) and onchange else ""

    def _tk(tk, parent, pal):
        var = tk.BooleanVar(value=bool(checked))
        cb = tk.Checkbutton(
            parent, text=str(label_text), variable=var,
            bg=parent["bg"], fg=pal["fg"], selectcolor=pal["input"],
            activebackground=parent["bg"], activeforeground=pal["fg"],
            command=(lambda: onchange(var.get())) if callable(onchange) else None,
        )
        cb.pack(anchor="w", pady=2)
        return cb

    return Component(
        lambda: f"<label style='display:flex;align-items:center;gap:8px;cursor:pointer;'><input type='checkbox'{chk}{id_attr}{oc_attr} /> <span>{label_text}</span></label>",
        {"label": label_text, "checked": checked},
        tk_builder=_tk,
    )


def switch(label_text="Toggle", checked=False, id=None, onchange=""):
    return checkbox(label_text, checked=checked, id=id, onchange=onchange)


def select(options, selected=None, id=None, onchange=""):
    id_attr = f' id="{id}"' if id else ""
    oc_attr = f' onchange="{onchange}"' if isinstance(onchange, str) and onchange else ""
    opt_tags = []
    labels = []
    for opt in options:
        val = opt if isinstance(opt, str) else opt.get("value", "")
        lbl = opt if isinstance(opt, str) else opt.get("label", val)
        labels.append(str(lbl))
        sel = " selected" if val == selected else ""
        opt_tags.append(f"<option value='{val}'{sel}>{lbl}</option>")

    def _tk(tk, parent, pal):
        var = tk.StringVar(value=str(selected or (labels[0] if labels else "")))
        om = tk.OptionMenu(parent, var, *(labels or [""]))
        om.configure(bg=pal["input"], fg=pal["fg"], highlightthickness=0)
        om.pack(anchor="w", pady=4)
        if callable(onchange):
            var.trace_add("write", lambda *_: onchange(var.get()))
        return om

    return Component(lambda: f"<select class='xgui-input'{id_attr}{oc_attr}>{''.join(opt_tags)}</select>", {"options": options}, tk_builder=_tk)


def textarea(placeholder="", rows=4, id=None, value=""):
    id_attr = f' id="{id}"' if id else ""

    def _tk(tk, parent, pal):
        txt = tk.Text(parent, height=rows, bg=pal["input"], fg=pal["fg"], insertbackground=pal["fg"], font=("Segoe UI", 10))
        if value:
            txt.insert("1.0", str(value))
        txt.pack(fill="x", pady=4)
        return txt

    return Component(lambda: f"<textarea class='xgui-input' rows='{rows}' placeholder='{placeholder}'{id_attr}>{value}</textarea>", {"placeholder": placeholder, "rows": rows}, tk_builder=_tk)


def progress(value=50, max_val=100):
    def _tk(tk, parent, pal):
        from tkinter import ttk
        pb = ttk.Progressbar(parent, maximum=max_val, value=value, mode="determinate")
        pb.pack(fill="x", pady=6)
        return pb

    return Component(lambda: f"<progress value='{value}' max='{max_val}' style='width:100%;height:10px;border-radius:6px;'></progress>", {"value": value, "max": max_val}, tk_builder=_tk)


def badge(text, variant="primary"):
    colors = {
        "primary": ("#3b82f6", "rgba(59,130,246,0.15)"),
        "success": ("#10b981", "rgba(16,185,129,0.15)"),
        "warning": ("#f59e0b", "rgba(245,158,11,0.15)"),
        "danger":  ("#ef4444", "rgba(239,68,68,0.15)")
    }
    fg, bg = colors.get(variant, colors["primary"])

    def _tk(tk, parent, pal):
        lbl = tk.Label(parent, text=f" {text} ", bg=fg, fg="#ffffff", font=("Segoe UI", 8, "bold"), padx=6, pady=2)
        lbl.pack(anchor="w", pady=2)
        return lbl

    return Component(lambda: f"<span style='display:inline-block;padding:2px 8px;font-size:0.75rem;font-weight:600;border-radius:9999px;color:{fg};background:{bg};border:1px solid {fg}40;'>{text}</span>", {"text": text}, tk_builder=_tk)


def render_html(win, theme_override=""):
    if hasattr(win, "render_html"):
        return win.render_html()
    return f"<html><head><style>{theme_override}</style></head><body><h1>{getattr(win, 'title', 'XGUI')}</h1></body></html>"


def tabs(items):
    def _r():
        uid = abs(hash(tuple(t for t, _ in items))) % 100000
        btns = "".join(
            f"<button class='xgui-btn' style='margin-right:6px' "
            f"onclick=\"document.querySelectorAll('.xg-tab-{uid}').forEach((e,i)=>e.style.display=i==={i}?'block':'none')\">{t}</button>"
            for i, (t, _) in enumerate(items)
        )
        panels = "".join(
            f"<div class='xgui-card xg-tab-{uid}' style='display:{'block' if i == 0 else 'none'}'>{b.to_html() if hasattr(b, 'to_html') else b}</div>"
            for i, (_, b) in enumerate(items)
        )
        return f"<div><div style='margin-bottom:10px'>{btns}</div>{panels}</div>"

    def _tk(tk, parent, pal):
        from tkinter import ttk
        nb = ttk.Notebook(parent)
        nb.pack(fill="both", expand=True, pady=6)
        for title_t, body in items:
            tab_frame = tk.Frame(nb, bg=pal["card"], padx=12, pady=12)
            nb.add(tab_frame, text=str(title_t))
            if isinstance(body, Component):
                _render_tk_component(tk, tab_frame, body, pal)
            else:
                tk.Label(tab_frame, text=str(body), bg=pal["card"], fg=pal["fg"], anchor="w", justify="left").pack(fill="x")
        return nb

    return Component(_r, {"items": items}, tk_builder=_tk)


def accordion(title, body):
    def _tk(tk, parent, pal):
        fr = tk.Frame(parent, bg=pal["card"], padx=10, pady=8, highlightbackground=pal["border"], highlightthickness=1)
        fr.pack(fill="x", pady=4)
        content_lbl = tk.Label(fr, text=str(body), bg=pal["card"], fg=pal["fg"], anchor="w", justify="left")
        shown = {"v": False}
        def _toggle():
            shown["v"] = not shown["v"]
            if shown["v"]:
                content_lbl.pack(fill="x", pady=(6, 0))
            else:
                content_lbl.pack_forget()
        tk.Button(fr, text=f"▸ {title}", command=_toggle, bg=pal["card"], fg=pal["fg"], relief="flat", font=("Segoe UI", 10, "bold"), anchor="w").pack(fill="x")
        return fr

    return Component(lambda: f"<details class='xgui-card'><summary style='cursor:pointer;font-weight:600'>{title}</summary><div style='margin-top:8px'>{body}</div></details>", {"title": title}, tk_builder=_tk)


def toast(message, kind="info"):
    colors = {"info": "#38bdf8", "success": "#34d399", "warning": "#fbbf24", "danger": "#fb7185"}
    c = colors.get(kind, "#38bdf8")

    def _tk(tk, parent, pal):
        fr = tk.Frame(parent, bg=pal["card"], padx=12, pady=8, highlightbackground=c, highlightthickness=2)
        fr.pack(fill="x", pady=4)
        tk.Label(fr, text=str(message), bg=pal["card"], fg=pal["fg"], font=("Segoe UI", 10), anchor="w").pack(fill="x")
        return fr

    return Component(lambda: f"<div style='padding:10px 14px;border-radius:10px;border-left:4px solid {c};background:rgba(15,23,42,0.85);color:#f8fafc;'>{message}</div>", {"message": message}, tk_builder=_tk)


def data_table(headers, rows):
    def _r():
        ths = "".join(f"<th style='text-align:left;padding:8px;border-bottom:1px solid #334155'>{h}</th>" for h in headers)
        trs = "".join("<tr>" + "".join(f"<td style='padding:8px;border-bottom:1px solid #1e293b'>{c}</td>" for c in r) + "</tr>" for r in rows)
        return f"<table style='width:100%;border-collapse:collapse'><thead><tr>{ths}</tr></thead><tbody>{trs}</tbody></table>"

    def _tk(tk, parent, pal):
        from tkinter import ttk
        cols = [str(h) for h in headers]
        tree = ttk.Treeview(parent, columns=cols, show="headings", height=min(10, max(3, len(rows))))
        for h in cols:
            tree.heading(h, text=h)
            tree.column(h, width=120, anchor="w")
        for r in rows:
            tree.insert("", "end", values=[str(c) for c in r])
        tree.pack(fill="x", pady=6)
        return tree

    return Component(_r, {"headers": headers, "rows": rows}, tk_builder=_tk)


def alert(title, message=""):
    tk = get_tk()
    if tk is not None:
        try:
            from tkinter import messagebox
            r = tk.Tk(); r.withdraw()
            messagebox.showinfo(str(title), str(message))
            r.destroy()
            return True
        except Exception:
            pass
    print(f"[XGUI Alert] {title}: {message}")
    return True


def confirm(title, message=""):
    tk = get_tk()
    if tk is not None:
        try:
            from tkinter import messagebox
            r = tk.Tk(); r.withdraw()
            ans = messagebox.askyesno(str(title), str(message))
            r.destroy()
            return ans
        except Exception:
            pass
    return False


EXPORT = XModule(
    "XGUI",
    window=window, card=card, button=button, text_input=text_input, input_field=input_field,
    slider=slider, row=row, col=col, render_html=render_html, GUIWindow=GUIWindow, THEMES=THEMES,
    checkbox=checkbox, switch=switch, select=select, textarea=textarea, progress=progress, badge=badge,
    tabs=tabs, accordion=accordion, toast=toast, data_table=data_table,
    heading=heading, label=label, divider=divider, State=State, alert=alert, confirm=confirm,
)
