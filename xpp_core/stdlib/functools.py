"""
functools - Higher-order Functions and Operations on Callable Objects for X++ v0.5.0
"""

import functools as _ft
from . import XModule

def reduce(function, iterable, initializer=None):
    if initializer is None:
        return _ft.reduce(function, iterable)
    return _ft.reduce(function, iterable, initializer)

def partial(func, *args, **keywords):
    return _ft.partial(func, *args, **keywords)

def memoize(func):
    cache = {}
    def wrapper(*args):
        if args not in cache:
            cache[args] = func(*args)
        return cache[args]
    return wrapper

def compose(*functions):
    def _c(x):
        for f in reversed(functions):
            x = f(x)
        return x
    return _c

def pipe(val, *functions):
    for f in functions:
        val = f(val)
    return val

def once(fn):
    called = False
    result = None
    def wrapper(*args, **kwargs):
        nonlocal called, result
        if not called:
            result = fn(*args, **kwargs)
            called = True
        return result
    return wrapper

def retry(fn, attempts=3, delay=0.0):
    import time as _t
    last_err = None
    for _ in range(max(1, int(attempts))):
        try:
            return fn()
        except Exception as e:
            last_err = e
            if delay > 0:
                _t.sleep(delay)
    raise last_err

lru_cache = _ft.lru_cache

EXPORT = XModule(
    "functools",
    reduce=reduce, partial=partial, memoize=memoize, compose=compose,
    pipe=pipe, once=once, retry=retry, lru_cache=lru_cache
)
