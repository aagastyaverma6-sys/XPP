"""
logging - Structured, Colorized & File-Aware Logging Module for X++ v0.5.0
"""

import json as _json
import sys as _sys
import time as _time
from . import XModule

DEBUG = 10
INFO = 20
WARNING = 30
ERROR = 40
CRITICAL = 50

_LEVEL_NAMES = {DEBUG: "DEBUG", INFO: "INFO", WARNING: "WARNING", ERROR: "ERROR", CRITICAL: "CRITICAL"}
_LEVEL_COLORS = {DEBUG: "\033[36m", INFO: "\033[32m", WARNING: "\033[33m", ERROR: "\033[31m", CRITICAL: "\033[1;31m"}
_RESET = "\033[0m"


class Logger:
    def __init__(self, name="xpp", level=INFO, filepath=None, json_mode=False):
        self.name = name
        self.level = level
        self.filepath = filepath
        self.json_mode = json_mode
        self.history = []

    def set_level(self, level):
        self.level = level

    def _emit(self, lvl, msg, **meta):
        if lvl < self.level:
            return
        ts = _time.strftime("%Y-%m-%d %H:%M:%S")
        lname = _LEVEL_NAMES.get(lvl, "INFO")
        self.history.append({"ts": ts, "level": lname, "logger": self.name, "msg": str(msg), "meta": meta})
        if self.json_mode:
            line = _json.dumps({"ts": ts, "level": lname, "logger": self.name, "msg": str(msg), **meta})
        else:
            meta_str = (" " + " ".join(f"{k}={v}" for k, v in meta.items())) if meta else ""
            color = _LEVEL_COLORS.get(lvl, "")
            line = f"{color}[{ts}] [{self.name}/{lname}]{_RESET} {msg}{meta_str}"
        stream = _sys.stderr if lvl >= ERROR else _sys.stdout
        print(line, file=stream)
        if self.filepath:
            plain = f"[{ts}] [{self.name}/{lname}] {msg}"
            with open(self.filepath, "a", encoding="utf-8") as f:
                f.write(plain + "\n")

    def debug(self, msg, **meta): self._emit(DEBUG, msg, **meta)
    def info(self, msg, **meta): self._emit(INFO, msg, **meta)
    def warning(self, msg, **meta): self._emit(WARNING, msg, **meta)
    def error(self, msg, **meta): self._emit(ERROR, msg, **meta)
    def critical(self, msg, **meta): self._emit(CRITICAL, msg, **meta)


_DEFAULT_LOGGER = Logger("xpp", INFO)

def set_level(level):
    if isinstance(level, str):
        level = {"DEBUG": DEBUG, "INFO": INFO, "WARNING": WARNING, "WARN": WARNING, "ERROR": ERROR, "CRITICAL": CRITICAL}.get(level.upper(), INFO)
    _DEFAULT_LOGGER.set_level(level)

def basicConfig(level=INFO, filepath=None, filename=None, json_mode=False, **kwargs):
    set_level(level)
    if filepath or filename:
        _DEFAULT_LOGGER.filepath = filepath or filename
    _DEFAULT_LOGGER.json_mode = json_mode

def debug(msg, **meta): _DEFAULT_LOGGER.debug(msg, **meta)
def info(msg, **meta): _DEFAULT_LOGGER.info(msg, **meta)
def warning(msg, **meta): _DEFAULT_LOGGER.warning(msg, **meta)
def error(msg, **meta): _DEFAULT_LOGGER.error(msg, **meta)
def critical(msg, **meta): _DEFAULT_LOGGER.critical(msg, **meta)
def get_logger(name="xpp", level=INFO, filepath=None, json_mode=False):
    return Logger(name, level=level, filepath=filepath, json_mode=json_mode)


EXPORT = XModule(
    "logging",
    DEBUG=DEBUG, INFO=INFO, WARNING=WARNING, ERROR=ERROR, CRITICAL=CRITICAL,
    Logger=Logger, get_logger=get_logger, set_level=set_level, basicConfig=basicConfig,
    debug=debug, info=info, warning=warning, error=error, critical=critical,
)
