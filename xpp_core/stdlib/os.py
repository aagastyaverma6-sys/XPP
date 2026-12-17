"""
os - Operating System & Filesystem Module for X++
"""

import os as _os
import sys as _sys
from . import XModule

def name(): return _os.name
def getcwd(): return _os.getcwd()
def chdir(path): return _os.chdir(path)
def listdir(path="."): return _os.listdir(path)
def mkdir(path): return _os.mkdir(path)
def makedirs(path): return _os.makedirs(path, exist_ok=True)
def remove(path): return _os.remove(path)
def rmdir(path): return _os.rmdir(path)
def rename(src, dst): return _os.rename(src, dst)
def environ(): return dict(_os.environ)
def getenv(k, default=None): return _os.getenv(k, default)
def setenv(k, v): _os.environ[k] = str(v)
def path_exists(p): return _os.path.exists(p)
def path_isdir(p): return _os.path.isdir(p)
def path_isfile(p): return _os.path.isfile(p)
def path_join(*parts): return _os.path.join(*parts)
def path_split(p): return list(_os.path.split(p))
def path_basename(p): return _os.path.basename(p)
def path_dirname(p): return _os.path.dirname(p)
def path_ext(p): return _os.path.splitext(p)[1]
def system(cmd): return _os.system(cmd)

# --- v0.5.0 Level-Up: Walk, Path Helpers, CPU Count & Touch ---
def walk(top="."): return list(_os.walk(top))
def abspath(p): return _os.path.abspath(p)
def realpath(p): return _os.path.realpath(p)
def relpath(p, start="."): return _os.path.relpath(p, start)
def cpu_count(): return _os.cpu_count() or 1
def file_size(p): return _os.path.getsize(p)
def touch(p):
    with open(p, "a", encoding="utf-8"):
        _os.utime(p, None)

EXPORT = XModule(
    "os",
    name=_os.name, path=_os.path, getcwd=getcwd, chdir=chdir, listdir=listdir, walk=walk,
    mkdir=mkdir, makedirs=makedirs, remove=remove, rmdir=rmdir, rename=rename, touch=touch,
    environ=environ, getenv=getenv, setenv=setenv, cpu_count=cpu_count, file_size=file_size,
    path_exists=path_exists, path_isdir=path_isdir, path_isfile=path_isfile,
    path_join=path_join, path_split=path_split, path_basename=path_basename,
    path_dirname=path_dirname, path_ext=path_ext, abspath=abspath, realpath=realpath, relpath=relpath,
    system=system
)
