"""
time - High-Resolution Clocks, Stopwatch, Benchmarking & Formatting for X++ v0.5.0
"""

import time as _time
from . import XModule


def time():
    return _time.time()


def sleep(seconds):
    _time.sleep(seconds)


def sleep_ms(ms):
    _time.sleep(ms / 1000.0)


def perf_counter():
    return _time.perf_counter()


def monotonic():
    return _time.monotonic()


def unix_ms():
    return int(_time.time() * 1000)


def ctime(secs=None):
    return _time.ctime(secs)


def strftime(fmt, t=None):
    return _time.strftime(fmt, t if t else _time.localtime())


def iso_now():
    return _time.strftime("%Y-%m-%dT%H:%M:%S", _time.localtime())


def format_duration(seconds):
    s = float(seconds)
    if s < 1e-3:
        return f"{s * 1e6:.1f}us"
    if s < 1.0:
        return f"{s * 1000:.2f}ms"
    if s < 60.0:
        return f"{s:.3f}s"
    mins, rem = divmod(s, 60)
    if mins < 60:
        return f"{int(mins)}m {rem:.1f}s"
    hrs, mins = divmod(mins, 60)
    return f"{int(hrs)}h {int(mins)}m {rem:.0f}s"


class Stopwatch:
    def __init__(self, autostart=True):
        self._start = _time.perf_counter() if autostart else None
        self._elapsed = 0.0
        self._laps = []

    def start(self):
        if self._start is None:
            self._start = _time.perf_counter()
        return self

    def stop(self):
        if self._start is not None:
            self._elapsed += _time.perf_counter() - self._start
            self._start = None
        return self._elapsed

    def reset(self):
        self._start = None
        self._elapsed = 0.0
        self._laps.clear()
        return self

    def lap(self):
        cur = self.elapsed()
        self._laps.append(cur)
        return cur

    def elapsed(self):
        if self._start is not None:
            return self._elapsed + (_time.perf_counter() - self._start)
        return self._elapsed

    def laps(self):
        return list(self._laps)


def measure(fn, iterations=1):
    t0 = _time.perf_counter()
    res = None
    for _ in range(max(1, int(iterations))):
        res = fn()
    dt = _time.perf_counter() - t0
    return {"result": res, "total_sec": dt, "avg_sec": dt / max(1, int(iterations)), "formatted": format_duration(dt)}


EXPORT = XModule(
    "time",
    time=time, sleep=sleep, sleep_ms=sleep_ms, perf_counter=perf_counter,
    monotonic=monotonic, unix_ms=unix_ms, ctime=ctime, strftime=strftime,
    iso_now=iso_now, format_duration=format_duration,
    Stopwatch=Stopwatch, measure=measure,
)
