"""
urllib - URL Handling Modules for X++
"""

import urllib.parse as _parse
import urllib.request as _req
from . import XModule

def quote(s): return _parse.quote(str(s))
def unquote(s): return _parse.unquote(str(s))
def urlencode(d): return _parse.urlencode(d)
def urljoin(base, url): return _parse.urljoin(base, url)
def urlparse(url):
    p = _parse.urlparse(url)
    return {"scheme": p.scheme, "netloc": p.netloc, "path": p.path, "query": p.query, "fragment": p.fragment}
def urlopen(url):
    with _req.urlopen(url) as resp:
        return resp.read().decode("utf-8", errors="replace")

# --- v0.5.0 Level-Up: Query Parsing, URL Builder & Validator ---
def parse_qs(qs):
    return {k: v[0] if len(v) == 1 else v for k, v in _parse.parse_qs(str(qs)).items()}

def build_url(base, params=None):
    if not params:
        return str(base)
    sep = "&" if "?" in str(base) else "?"
    return f"{base}{sep}{_parse.urlencode(params)}"

def is_valid_url(url):
    p = _parse.urlparse(str(url))
    return bool(p.scheme in ("http", "https", "ftp", "ws", "wss") and p.netloc)

def urlretrieve(url, dest_path):
    with _req.urlopen(url) as resp, open(dest_path, "wb") as out:
        data = resp.read()
        out.write(data)
        return {"path": dest_path, "bytes": len(data)}

def add_query(url, params):
    return build_url(url, params)

def strip_query(url):
    p = _parse.urlparse(str(url))
    return _parse.urlunparse((p.scheme, p.netloc, p.path, "", "", ""))

EXPORT = XModule(
    "urllib",
    quote=quote, unquote=unquote, urlencode=urlencode, parse_qs=parse_qs,
    urljoin=urljoin, urlparse=urlparse, urlopen=urlopen, urlretrieve=urlretrieve,
    build_url=build_url, add_query=add_query, strip_query=strip_query, is_valid_url=is_valid_url
)
