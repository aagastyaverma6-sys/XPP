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

EXPORT = XModule(
    "json",
    dumps=dumps, loads=loads, dump=dump, load=load,
    pretty=pretty, minify=minify, merge=merge, query_path=query_path
)
