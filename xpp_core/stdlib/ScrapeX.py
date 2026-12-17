"""
ScrapeX - High-Performance Web Scraping Module for X++
Fetches web resources, parses DOM structures, extracts tables/links/forms,
and selects nodes using modern CSS selectors.
"""

import urllib.request
import urllib.parse
import re
from html.parser import HTMLParser
from . import XModule

try:
    import requests as _requests
except Exception:
    _requests = None

try:
    from bs4 import BeautifulSoup as _BeautifulSoup
except Exception:
    _BeautifulSoup = None

class DOMNode:
    """Represents an HTML DOM element node."""
    def __init__(self, tag, attrs=None, text=""):
        self.tag = tag.lower()
        self.attrs = attrs or {}
        self.text_content = text
        self.children = []
        self.parent = None

    def add_child(self, child):
        child.parent = self
        self.children.append(child)

    @property
    def id(self):
        return self.attrs.get("id", "")

    @property
    def classes(self):
        return self.attrs.get("class", "").split()

    def get_text(self):
        parts = [self.text_content]
        for c in self.children:
            parts.append(c.get_text())
        return " ".join("".join(parts).split())

    def __getitem__(self, item):
        if hasattr(self, item):
            return getattr(self, item)
        if item in self.attrs:
            return self.attrs[item]
        raise KeyError(item)

    def __repr__(self):
        return f"<{self.tag} id='{self.id}' class='{' '.join(self.classes)}'>{self.text_content[:20]}</{self.tag}>"


class _DOMBuilder(HTMLParser):
    def __init__(self):
        super().__init__()
        self.root = DOMNode("root")
        self.stack = [self.root]

    def handle_starttag(self, tag, attrs):
        attr_dict = dict(attrs)
        node = DOMNode(tag, attr_dict)
        self.stack[-1].add_child(node)
        if tag not in ("br", "hr", "img", "input", "meta", "link"):
            self.stack.append(node)

    def handle_endtag(self, tag):
        if len(self.stack) > 1 and self.stack[-1].tag == tag.lower():
            self.stack.pop()

    def handle_data(self, data):
        if self.stack:
            self.stack[-1].text_content += data


# ------------------------------------------------------------- Network Fetch
def fetch(url, headers=None, timeout=20):
    headers = headers or {"User-Agent": "Mozilla/5.0 (compatible; ScrapeX/0.5.1)"}
    try:
        import requests as _req_lib
        r = _req_lib.get(url, headers=headers, timeout=timeout)
        r.raise_for_status()
        return r.text
    except ImportError:
        pass
    req = urllib.request.Request(url, headers=headers)
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return resp.read().decode("utf-8", errors="replace")

def get(url, params=None, headers=None):
    if params:
        url += ("?" if "?" not in url else "&") + urllib.parse.urlencode(params)
    return fetch(url, headers=headers)

def post(url, data=None, headers=None):
    headers = headers or {"User-Agent": "Mozilla/5.0 (compatible; ScrapeX/0.5.1)"}
    try:
        import requests as _req_lib
        r = _req_lib.post(url, data=data, headers=headers, timeout=20)
        r.raise_for_status()
        return r.text
    except ImportError:
        pass
    encoded = urllib.parse.urlencode(data).encode("utf-8") if isinstance(data, dict) else (data.encode("utf-8") if data else b"")
    req = urllib.request.Request(url, data=encoded, headers=headers)
    with urllib.request.urlopen(req) as resp:
        return resp.read().decode("utf-8", errors="replace")


# ---------------------------------------------------------------- DOM Parsing
def parse(html_str):
    builder = _DOMBuilder()
    builder.feed(html_str)
    return builder.root

def soup(html_str):
    try:
        from bs4 import BeautifulSoup
        return BeautifulSoup(html_str, "html.parser")
    except Exception:
        return parse(html_str)


def _matches_single(node: DOMNode, sel: str) -> bool:
    sel = sel.strip()
    if not sel or node.tag == "root":
        return False
    # Support compound tokens like div.card#main[data-x=1]
    parts = re.findall(r"(#[A-Za-z0-9_-]+|\.[A-Za-z0-9_-]+|\[[^\]]+\]|[A-Za-z0-9_*-]+)", sel)
    if not parts:
        return False
    for part in parts:
        if part == "*":
            continue
        elif part.startswith("#"):
            if node.id != part[1:]:
                return False
        elif part.startswith("."):
            if part[1:] not in node.classes:
                return False
        elif part.startswith("["):
            m = re.match(r"^\[([A-Za-z0-9_-]+)(?:([*^$~|]?=)['\"]?(.*?)['\"]?)?\]$", part)
            if not m:
                return False
            attr_name, op, val = m.groups()
            if attr_name not in node.attrs:
                return False
            if op is not None:
                actual = str(node.attrs.get(attr_name, ""))
                if op == "=" and actual != val:
                    return False
                elif op == "*=" and val not in actual:
                    return False
                elif op == "^=" and not actual.startswith(val):
                    return False
                elif op == "$=" and not actual.endswith(val):
                    return False
        else:
            if node.tag != part.lower():
                return False
    return True


def _matches_selector(node: DOMNode, sel: str) -> bool:
    for branch in sel.split(","):
        branch = branch.strip()
        if not branch:
            continue
        tokens = re.split(r"\s*(>)\s*|\s+", branch)
        tokens = [t for t in tokens if t]
        if not tokens:
            continue
        if not _matches_single(node, tokens[-1]):
            continue
        if len(tokens) == 1:
            return True
        # Walk backwards up parent chain
        cur = node
        idx = len(tokens) - 2
        ok = True
        while idx >= 0:
            if tokens[idx] == ">":
                idx -= 1
                if cur.parent is None or not _matches_single(cur.parent, tokens[idx]):
                    ok = False
                    break
                cur = cur.parent
                idx -= 1
            else:
                p = cur.parent
                matched = False
                while p is not None:
                    if _matches_single(p, tokens[idx]):
                        cur = p
                        matched = True
                        break
                    p = p.parent
                if not matched:
                    ok = False
                    break
                idx -= 1
        if ok:
            return True
    return False


def _collect_all(node: DOMNode):
    res = [node]
    for c in node.children:
        res.extend(_collect_all(c))
    return res


def select(dom: DOMNode, selector: str):
    """Selects elements matching a CSS selector (supports compound, descendant, child, attr ops, comma)."""
    all_nodes = _collect_all(dom)
    return [n for n in all_nodes if _matches_selector(n, selector)]


def select_one(dom: DOMNode, selector: str):
    nodes = select(dom, selector)
    return nodes[0] if nodes else None


def text(node: DOMNode):
    return node.get_text() if node else ""

def attr(node: DOMNode, name: str):
    return node.attrs.get(name, "") if node else ""

def attrs(node: DOMNode):
    return dict(node.attrs) if node else {}


# -------------------------------------------------------- High-Level Helpers
def extract_links(html_or_dom, base_url=""):
    dom = parse(html_or_dom) if isinstance(html_or_dom, str) else html_or_dom
    links = []
    for a in select(dom, "a"):
        href = a.attrs.get("href", "")
        if href:
            full = urllib.parse.urljoin(base_url, href) if base_url else href
            links.append({"href": full, "text": a.get_text()})
    return links


def extract_tables(html_or_dom):
    dom = parse(html_or_dom) if isinstance(html_or_dom, str) else html_or_dom
    tables = []
    for t in select(dom, "table"):
        rows = []
        for tr in select(t, "tr"):
            cells = [c.get_text() for c in tr.children if c.tag in ("td", "th")]
            if cells:
                rows.append(cells)
        if rows:
            tables.append(rows)
    return tables


def extract_images(html_or_dom, base_url=""):
    dom = parse(html_or_dom) if isinstance(html_or_dom, str) else html_or_dom
    images = []
    for img in select(dom, "img"):
        src = img.attrs.get("src", "")
        if src:
            full = urllib.parse.urljoin(base_url, src) if base_url else src
            images.append({"src": full, "alt": img.attrs.get("alt", "")})
    return images


def extract_table(html_or_dom):
    tables = extract_tables(html_or_dom)
    if tables:
        t = tables[0]
        headers = t[0] if t else []
        rows = t[1:] if len(t) > 1 else []
        return {"headers": headers, "rows": rows}
    return {"headers": [], "rows": []}

def extract_meta_tags(html_or_dom):
    dom = parse(html_or_dom) if isinstance(html_or_dom, str) else html_or_dom
    metas = []
    for m in select(dom, "meta"):
        metas.append(dict(m.attrs))
    return metas

def extract_headings(html_or_dom):
    dom = parse(html_or_dom) if isinstance(html_or_dom, str) else html_or_dom
    res = {"h1": [], "h2": [], "h3": [], "h4": [], "h5": [], "h6": []}
    for tag in res:
        for node in select(dom, tag):
            res[tag].append(node.get_text())
    return res

def extract_forms(html_or_dom):
    dom = parse(html_or_dom) if isinstance(html_or_dom, str) else html_or_dom
    forms = []
    for f in select(dom, "form"):
        form_info = {
            "action": f.attrs.get("action", ""),
            "method": f.attrs.get("method", "GET").upper(),
            "inputs": []
        }
        for inp in select(f, "input"):
            form_info["inputs"].append({
                "name": inp.attrs.get("name", ""),
                "type": inp.attrs.get("type", "text"),
                "value": inp.attrs.get("value", "")
            })
        forms.append(form_info)
    return forms

def strip_tags(html):
    return re.sub(r'<[^>]*>', '', str(html))

def clean_text(html):
    raw = strip_tags(html)
    return " ".join(raw.split())

def extract_emails(text_or_html):
    s = str(text_or_html)
    matches = re.findall(r'[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+', s)
    return list(dict.fromkeys(matches))

def extract_urls(text_or_html):
    s = str(text_or_html)
    matches = re.findall(r'https?://[^\s"\'<>]+', s)
    return list(dict.fromkeys(matches))

get_text = text

# --- v0.5.0 Level-Up: Session, OpenGraph, JSON-LD, RSS & HTML-to-Markdown ---
class Session:
    """Persistent HTTP scraping session with default headers and retry logic."""
    def __init__(self, headers=None, retries=2):
        self.headers = {"User-Agent": "XPP-ScrapeX/0.5.0"}
        if headers:
            self.headers.update(headers)
        self.retries = retries
        self.cookies = {}

    def get(self, url, timeout=10):
        last_err = None
        for _ in range(max(1, self.retries)):
            try:
                return fetch(url, headers=self.headers, timeout=timeout)
            except Exception as e:
                last_err = e
        raise last_err

def extract_opengraph(html):
    tree = parse(html) if isinstance(html, str) else html
    og = {}
    for m in tree.select("meta"):
        prop = m.attrs.get("property", "") or m.attrs.get("name", "")
        if prop.startswith("og:") or prop.startswith("twitter:"):
            og[prop] = m.attrs.get("content", "")
    return og

def extract_json_ld(html):
    import json as _json
    s = str(html)
    items = []
    for m in re.findall(r'<script[^>]*type=["\']application/ld\+json["\'][^>]*>([\s\S]*?)</script>', s, re.I):
        try:
            items.append(_json.loads(m.strip()))
        except Exception:
            pass
    return items

def extract_rss(xml_text):
    items = []
    for block in re.findall(r'<item\b[^>]*>([\s\S]*?)</item>', str(xml_text), re.I):
        def _tag(t):
            m = re.search(rf'<{t}[^>]*>([\s\S]*?)</{t}>', block, re.I)
            return re.sub(r'<!\[CDATA\[([\s\S]*?)\]\]>', r'\1', m.group(1)).strip() if m else ""
        items.append({"title": _tag("title"), "link": _tag("link"), "description": clean_text(_tag("description")), "pubDate": _tag("pubDate")})
    return items

def to_markdown(html):
    s = str(html)
    s = re.sub(r'<h1[^>]*>(.*?)</h1>', r'\n# \1\n', s, flags=re.I | re.S)
    s = re.sub(r'<h2[^>]*>(.*?)</h2>', r'\n## \1\n', s, flags=re.I | re.S)
    s = re.sub(r'<h3[^>]*>(.*?)</h3>', r'\n### \1\n', s, flags=re.I | re.S)
    s = re.sub(r'<li[^>]*>(.*?)</li>', r'- \1\n', s, flags=re.I | re.S)
    s = re.sub(r'<a[^>]*href=["\']([^"\']+)["\'][^>]*>(.*?)</a>', r'[\2](\1)', s, flags=re.I | re.S)
    s = re.sub(r'<(strong|b)[^>]*>(.*?)</\1>', r'**\2**', s, flags=re.I | re.S)
    s = re.sub(r'<(em|i)[^>]*>(.*?)</\1>', r'*\2*', s, flags=re.I | re.S)
    s = re.sub(r'<p[^>]*>(.*?)</p>', r'\1\n\n', s, flags=re.I | re.S)
    return re.sub(r'\n{3,}', '\n\n', strip_tags(s)).strip()

EXPORT = XModule(
    "ScrapeX",
    DOMNode=DOMNode, Session=Session,
    fetch=fetch, get=get, post=post, parse=parse,
    select=select, select_one=select_one, text=text, get_text=get_text, attr=attr, attrs=attrs,
    extract_links=extract_links, extract_tables=extract_tables, extract_table=extract_table, extract_images=extract_images,
    extract_meta_tags=extract_meta_tags, extract_headings=extract_headings, extract_forms=extract_forms,
    extract_opengraph=extract_opengraph, extract_json_ld=extract_json_ld, extract_rss=extract_rss,
    strip_tags=strip_tags, clean_text=clean_text, to_markdown=to_markdown,
    extract_emails=extract_emails, extract_urls=extract_urls
)

