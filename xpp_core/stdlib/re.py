"""
re - Regular Expressions, Pattern Extraction & Validation Module for X++ v0.5.0
"""

import re as _re
from . import XModule


def compile(pattern, flags=0):
    return _re.compile(pattern, flags)


def match(pattern, string, flags=0):
    m = _re.match(pattern, string, flags)
    return m.group(0) if m else None


def fullmatch(pattern, string, flags=0):
    m = _re.fullmatch(pattern, string, flags)
    return m.group(0) if m else None


def search(pattern, string, flags=0):
    m = _re.search(pattern, string, flags)
    return m.group(0) if m else None


def findall(pattern, string, flags=0):
    return _re.findall(pattern, string, flags)


def finditer(pattern, string, flags=0):
    return [{"match": m.group(0), "start": m.start(), "end": m.end(), "groups": list(m.groups())}
            for m in _re.finditer(pattern, string, flags)]


def named_groups(pattern, string, flags=0):
    m = _re.search(pattern, string, flags)
    return m.groupdict() if m else {}


def sub(pattern, repl, string, count=0, flags=0):
    return _re.sub(pattern, repl, string, count=count, flags=flags)


def split(pattern, string, maxsplit=0, flags=0):
    return _re.split(pattern, string, maxsplit=maxsplit, flags=flags)


def escape(pattern):
    return _re.escape(pattern)


def extract_emails(text):
    return _re.findall(r"[a-zA-Z0-9._%+\-]+@[a-zA-Z0-9.\-]+\.[a-zA-Z]{2,}", text)


def extract_urls(text):
    return _re.findall(r"https?://[^\s<>\"']+", text)


def extract_numbers(text):
    return [float(x) if "." in x else int(x) for x in _re.findall(r"-?\d+(?:\.\d+)?", text)]


def is_email(text):
    return bool(_re.fullmatch(r"[a-zA-Z0-9._%+\-]+@[a-zA-Z0-9.\-]+\.[a-zA-Z]{2,}", str(text).strip()))


def is_url(text):
    return bool(_re.fullmatch(r"https?://[^\s<>\"']+", str(text).strip()))


def is_ipv4(text):
    m = _re.fullmatch(r"(\d{1,3})\.(\d{1,3})\.(\d{1,3})\.(\d{1,3})", str(text).strip())
    return bool(m and all(0 <= int(g) <= 255 for g in m.groups()))


def slugify(text):
    s = _re.sub(r"[^\w\s-]", "", str(text).lower()).strip()
    return _re.sub(r"[\s_-]+", "-", s)


EXPORT = XModule(
    "re",
    compile=compile, match=match, fullmatch=fullmatch, search=search,
    findall=findall, finditer=finditer, named_groups=named_groups,
    sub=sub, split=split, escape=escape,
    extract_emails=extract_emails, extract_urls=extract_urls,
    extract_numbers=extract_numbers, is_email=is_email,
    is_url=is_url, is_ipv4=is_ipv4, slugify=slugify,
)
