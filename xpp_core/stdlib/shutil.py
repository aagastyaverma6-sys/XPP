"""
shutil - High-Level File, Directory, Sync & Archive Operations for X++ v0.5.0
"""

import os as _os
import shutil as _shutil
from . import XModule


def copy(src, dst):
    return _shutil.copy(src, dst)


def copy2(src, dst):
    return _shutil.copy2(src, dst)


def copytree(src, dst, dirs_exist_ok=True):
    return _shutil.copytree(src, dst, dirs_exist_ok=dirs_exist_ok)


def move(src, dst):
    return _shutil.move(src, dst)


def rmtree(path, ignore_errors=False):
    _shutil.rmtree(path, ignore_errors=ignore_errors)


def which(cmd):
    return _shutil.which(cmd)


def disk_usage(path="."):
    du = _shutil.disk_usage(path)
    return {"total": du.total, "used": du.used, "free": du.free}


def make_archive(base_name, fmt="zip", root_dir="."):
    return _shutil.make_archive(base_name, fmt, root_dir=root_dir)


def unpack_archive(filename, extract_dir="."):
    _shutil.unpack_archive(filename, extract_dir)


def dir_size(path="."):
    total = 0
    for root, _, files in _os.walk(path):
        for f in files:
            fp = _os.path.join(root, f)
            try:
                total += _os.path.getsize(fp)
            except OSError:
                pass
    return total


EXPORT = XModule(
    "shutil",
    copy=copy, copy2=copy2, copytree=copytree, move=move, rmtree=rmtree, which=which,
    disk_usage=disk_usage, make_archive=make_archive, unpack_archive=unpack_archive,
    dir_size=dir_size,
)
