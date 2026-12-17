"""
Xanmin8 - Backwards-compatible alias for Xanim8 (Mathematical Animation Engine).
"""

from . import XModule
from .Xanim8 import *  # noqa: F401, F403
from .Xanim8 import EXPORT as _XANIM8_EXPORT

EXPORT = XModule("Xanmin8", **{k: v for k, v in _XANIM8_EXPORT.items()})
