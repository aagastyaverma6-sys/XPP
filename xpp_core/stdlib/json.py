"""
json - JSON Encoder and Decoder Module for X++ v0.5.0
"""

import json as _json
from . import XModule

def dumps(obj, indent=None): return _json.dumps(obj, indent=indent)
def loads(s): return _json.loads(s)
def dump(obj, filepath, indent=2):
    with open(filepath, "w", encoding="utf-8") as f:
        _json.dump(obj, f, indent=indent)
def load(filepath):
    with open(filepath, "r", encoding="utf-8") as f:
        return _json.load(f)

def pretty(obj, indent=2): return _json.dumps(obj, indent=indent, ensure_ascii=False)
def minify(obj): return _json.dumps(obj, separators=(",", ":"), ensure_ascii=False)

def merge(a, b):
    out = dict(a)
    for k, v in b.items():
        if k in out and isinstance(out[k], dict) and isinstance(v, dict):
            out[k] = merge(out[k], v)
        else:
            out[k] = v
    return out

def query_path(obj, path, default=None):
    cur = obj
    for part in str(path).split("."):
        if isinstance(cur, dict) and part in cur:
            cur = cur[part]
        elif isinstance(cur, list) and part.isdigit() and int(part) < len(cur):
            cur = cur[int(part)]
        else:
            return default
    return cur

def flatten(obj, prefix="", sep="."):
    out = {}
    if isinstance(obj, dict):
        for k, v in obj.items():
            key = f"{prefix}{sep}{k}" if prefix else str(k)
            if isinstance(v, dict):
                out.update(flatten(v, key, sep))
            else:
                out[key] = v
    return out

def diff(a, b):
    changed = {}
    for k in set(a.keys()) | set(b.keys()):
        if k not in a:
            changed[k] = {"added": b[k]}
        elif k not in b:
            changed[k] = {"removed": a[k]}
        elif a[k] != b[k]:
            changed[k] = {"from": a[k], "to": b[k]}
    return changed

def has_keys(obj, keys):
    return isinstance(obj, dict) and all(k in obj for k in keys)

def safe_loads(s, default=None):
    try:
        return _json.loads(s)
    except Exception:
        return default

EXPORT = XModule(
    "json",
    dumps=dumps, loads=loads, dump=dump, load=load,
    pretty=pretty, minify=minify, merge=merge, query_path=query_path,
    flatten=flatten, diff=diff, has_keys=has_keys, safe_loads=safe_loads
)
