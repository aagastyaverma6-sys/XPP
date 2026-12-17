#!/usr/bin/env python3
"""
X++ v0.4.9 – bulletproof one-shot setup engine (cross platform).

Run through setup.bat / setup.sh (or directly: python3 tools/xpp_setup.py --all)

Installs, when missing and possible:
  * pip deps (lark, requests) + editable install  -> `x`, `xpp`, `xite` commands
  * Direct CLI shims in ~/.local/bin or ~/.xpp/bin (guaranteed even offline)
  * xppvm native VM (ZCOM/ZITR/ZJIT)              -> prebuilt or compiled from source
  * X++ VS Code extension (syntax + FILE ICONS) + Code Runner run button
  * OS file-icon registration so .xp files show the X++ logo everywhere
  * PATH registration for x / xpp / xite / xppvm

Never needs admin where user-level installs are possible.
"""
import argparse
import json
import os
import platform
import shutil
import subprocess
import sys
import textwrap
from pathlib import Path

VERSION = "0.4.9"
ROOT = Path(__file__).resolve().parent.parent
ICONS = ROOT / "icons"
NATIVE = ROOT / "native"
BUILD = ROOT / "build"
VSCODE_EXT = ROOT / "vscode" / "xpp-vscode"
IS_WIN = os.name == "nt"
IS_MAC = sys.platform == "darwin"
HOME = Path.home()


def banner(msg):
    print("\n" + "=" * 68)
    print(f"  X++ v{VERSION} SETUP  •  {msg}")
    print("=" * 68)


def sh(cmd, cwd=None, check=False, env=None, echo=True, capture=False):
    if echo:
        print("  $ " + (" ".join(cmd) if isinstance(cmd, list) else cmd))
    try:
        return subprocess.run(
            cmd,
            cwd=cwd,
            env=env,
            shell=isinstance(cmd, str),
            capture_output=capture,
            text=True,
        )
    except FileNotFoundError as e:
        print(f"  ! command not found: {e}")
        return None
    except Exception as e:
        print(f"  ! command error: {e}")
        return None


def note(txt):
    print("  [OK] " + txt)


def warn(txt):
    print("  [!] " + txt)


def _is_valid_binary(path: Path) -> bool:
    """Verify binary exists, is non-empty, and is not an HTML/text error page."""
    if not path.is_file():
        return False
    try:
        if path.stat().st_size < 1024:
            return False
        head = path.read_bytes()[:4]
        if IS_WIN:
            return head[:2] == b"MZ"
        # ELF (\x7fELF) or Mach-O (\xfe\xed\xfa\xce / \xcf\xfa\xed\xfe / fat \xca\xfe\xba\xbe)
        return head in (
            b"\x7fELF",
            b"\xfe\xed\xfa\xce",
            b"\xce\xfa\xed\xfe",
            b"\xfe\xed\xfa\xcf",
            b"\xcf\xfa\xed\xfe",
            b"\xca\xfe\xba\xbe",
            b"\xbe\xba\xfe\xca",
        )
    except OSError:
        return False


def _resolve_python_executable():
    """Return a real Python interpreter path (never a PyInstaller-frozen setup.exe)."""
    if not getattr(sys, "frozen", False):
        return sys.executable
    for name in ("python3", "python", "py"):
        p = shutil.which(name)
        if p:
            if name == "py":
                try:
                    out = subprocess.check_output([p, "-3", "-c", "import sys; print(sys.executable)"], text=True, stderr=subprocess.DEVNULL).strip()
                    if out and Path(out).exists():
                        return out
                except Exception:
                    pass
            return p
    if IS_WIN:
        for base in (HOME / "AppData/Local/Programs/Python", Path("C:/")):
            for ver in ("Python313", "Python312", "Python311", "Python310", "Python39"):
                cand = base / ver / "python.exe"
                if cand.exists():
                    return str(cand)
    return "python3" if not IS_WIN else "python"


# --------------------------------------------------------------------------
# 1. Python deps + editable install (the `x` / `xpp` / `xite` commands)
# --------------------------------------------------------------------------
def install_python_pkg():
    banner("python packages")
    py = _resolve_python_executable()
    # Ensure pip exists if possible
    pip_check = sh([py, "-m", "pip", "--version"], echo=False, capture=True)
    if pip_check is None or pip_check.returncode != 0:
        sh([py, "-m", "ensurepip", "--user"], echo=False, capture=True)

    base = [py, "-m", "pip", "install"]
    attempts = [
        base + ["-e", str(ROOT)],
        base + ["-e", str(ROOT), "--user"],
        base + ["-e", str(ROOT), "--break-system-packages"],
        base + ["-e", str(ROOT), "--user", "--break-system-packages"],
        base + ["-e", str(ROOT), "--no-build-isolation", "--break-system-packages"],
        base + ["-e", str(ROOT), "--user", "--no-build-isolation", "--break-system-packages"],
    ]
    ok = False
    for a in attempts:
        r = sh(a, cwd=ROOT, echo=True)
        if r is not None and r.returncode == 0:
            ok = True
            break
    if not ok:
        warn("pip editable install failed – writing direct `x` / `xpp` / `xite` shims instead.")

    install_x_shim()

    # best-effort optional deps (lark = --strict-ast, requests = ITR/AI mode)
    for dep in ("lark", "requests"):
        try:
            __import__(dep.replace("-", "_"))
        except ImportError:
            for flags in (["--quiet"], ["--user", "--quiet"], ["--break-system-packages", "--quiet"], ["--user", "--break-system-packages", "--quiet"]):
                r = sh(base + [dep] + flags, echo=False)
                if r is not None and r.returncode == 0:
                    break
    note("python package & CLI shims ready")


def _x_script_dir():
    if IS_WIN:
        return HOME / ".xpp" / "bin"
    return HOME / ".local" / "bin"


def install_x_shim():
    """Guarantee `x`, `xpp`, and `xite` work even when pip/network is unavailable."""
    bin_dir = _x_script_dir()
    bin_dir.mkdir(parents=True, exist_ok=True)
    py = _resolve_python_executable()

    if IS_WIN:
        for name, mod in (("x", "xpp_core.cli"), ("xpp", "xpp_core.cli"), ("xite", "xite")):
            shim = bin_dir / f"{name}.cmd"
            shim.write_text(
                "@echo off\r\n"
                f'set "PYTHONPATH={ROOT};%PYTHONPATH%"\r\n'
                f'"{py}" -m {mod} %*\r\n',
                encoding="utf-8",
            )
        add_windows_path(str(bin_dir))
        note(f"CLI shims installed in {bin_dir}")
    else:
        for name, mod in (("x", "xpp_core.cli"), ("xpp", "xpp_core.cli"), ("xite", "xite")):
            shim = bin_dir / name
            shim.write_text(
                "#!/bin/sh\n"
                f'export PYTHONPATH="{ROOT}:${{PYTHONPATH:-}}"\n'
                f'exec "{py}" -m {mod} "$@"\n',
                encoding="utf-8",
            )
            shim.chmod(0o755)
        add_shell_path(str(bin_dir))
        note(f"CLI shims installed in {bin_dir}")


# --------------------------------------------------------------------------
# 2. Build or use prebuilt xppvm + install
# --------------------------------------------------------------------------
def find_gxx():
    g = shutil.which("g++") or shutil.which("clang++")
    if g:
        return g
    for p in (
        r"C:\msys64\mingw64\bin\g++.exe",
        r"C:\msys64\ucrt64\bin\g++.exe",
        r"C:\MinGW\bin\g++.exe",
        r"C:\Program Files\mingw64\bin\g++.exe",
    ):
        if Path(p).exists():
            return p
    return None


def find_existing_xppvm():
    cands = (
        [BUILD / "xppvm.exe", ROOT / "xppvm.exe"]
        if IS_WIN
        else [ROOT / "xppvm", BUILD / "xppvm"]
    )
    for c in cands:
        if _is_valid_binary(c):
            return c
    return None


def build_native():
    banner("native VM (xppvm)")
    g = find_gxx()
    if IS_WIN:
        if not g:
            warn("no C++ compiler (g++) found.")
            return False
        env = os.environ.copy()
        env["PATH"] = os.path.dirname(g) + os.pathsep + env.get("PATH", "")
        r = sh(["cmd", "/c", str(ROOT / "build_xppvm.bat")], cwd=ROOT, env=env)
        ok = r is not None and r.returncode == 0
    else:
        if not g or not shutil.which("make"):
            warn("g++/clang++ or make not found.")
            return False
        cxx = "clang++" if IS_MAC else os.environ.get("CXX", "g++")
        r = sh(["make", "-C", str(NATIVE), f"CXX={cxx}"], cwd=ROOT)
        ok = r is not None and r.returncode == 0
    note("xppvm build: " + ("ok" if ok else "failed"))
    return ok


def install_binary():
    banner("installing xppvm")
    src = find_existing_xppvm()
    runtime = NATIVE / "zjit_runtime.hpp"
    if not src:
        warn("xppvm binary not found – skipping native binary install (XCOM/XITR still work).")
        return False

    if not IS_WIN:
        try:
            src.chmod(0o755)
        except OSError:
            pass

    targets = []
    if IS_WIN:
        bin_dir = HOME / ".xpp" / "bin"
        bin_dir.mkdir(parents=True, exist_ok=True)
        targets.append(bin_dir)
        add_windows_path(str(bin_dir))
    else:
        bin_dir = HOME / ".local" / "bin"
        bin_dir.mkdir(parents=True, exist_ok=True)
        targets.append(bin_dir)
        if Path("/usr/local/bin").is_dir() and os.access("/usr/local/bin", os.W_OK):
            targets.insert(0, Path("/usr/local/bin"))

    installed_any = False
    for d in targets:
        try:
            dst_bin = d / src.name
            if src.resolve() != dst_bin.resolve():
                shutil.copy2(src, dst_bin)
            if not IS_WIN:
                dst_bin.chmod(0o755)
            if runtime.exists():
                dst_rt = d / "zjit_runtime.hpp"
                if runtime.resolve() != dst_rt.resolve():
                    shutil.copy2(runtime, dst_rt)
            installed_any = True
        except OSError as e:
            warn(f"could not copy to {d}: {e}")

    if not IS_WIN:
        add_shell_path(str(bin_dir))
    if installed_any:
        note("xppvm + zjit_runtime.hpp installed")
    return installed_any


# --------------------------------------------------------------------------
# 3. PATH registration
# --------------------------------------------------------------------------
def add_shell_path(path):
    block = f'\n# ---- X++ v{VERSION} ----\nexport PATH="{path}:$PATH"\nexport XPP_NATIVE_DIR="{path}"\n'
    candidates = [HOME / ".profile", HOME / ".bashrc", HOME / ".zshrc"]
    if IS_MAC:
        candidates = [HOME / ".zprofile", HOME / ".zshrc", HOME / ".bash_profile"]

    existing = [f for f in candidates if f.exists()]
    if any(path in f.read_text(errors="ignore") for f in existing):
        note("PATH already registered")
        return

    target = existing[0] if existing else candidates[0]
    try:
        with target.open("a", encoding="utf-8") as f:
            f.write(block)
        note(f"updated {target.name}")
    except OSError as e:
        warn(f"could not update {target}: {e}")


def add_windows_path(path):
    try:
        import winreg
    except ImportError:
        return
    try:
        k = winreg.OpenKey(
            winreg.HKEY_CURRENT_USER,
            "Environment",
            0,
            winreg.KEY_READ | winreg.KEY_SET_VALUE,
        )
        try:
            cur, _ = winreg.QueryValueEx(k, "Path")
        except OSError:
            cur = ""
        parts = [p for p in cur.split(";") if p.strip()]
        if any(p.lower() == path.lower() for p in parts):
            winreg.CloseKey(k)
            note("Windows PATH already registered")
            return
        new_path = ";".join(parts + [path])
        winreg.SetValueEx(k, "Path", 0, winreg.REG_EXPAND_SZ, new_path)
        winreg.CloseKey(k)
        try:
            import ctypes
            HWND_BROADCAST, WM_SETTINGCHANGE = 0xFFFF, 0x001A
            ctypes.windll.user32.SendMessageTimeoutW(
                HWND_BROADCAST, WM_SETTINGCHANGE, 0, "Environment", 2, 5000, None
            )
        except Exception:
            pass
        note("Windows user PATH registered (restart terminals / VS Code)")
    except OSError as e:
        warn(f"could not update Windows PATH: {e}")


# --------------------------------------------------------------------------
# 4. VS Code: extension (syntax + file icons) + Run button
# --------------------------------------------------------------------------
def find_code():
    c = shutil.which("code")
    if c:
        return c
    cands = []
    if IS_WIN:
        cands += [
            HOME / "AppData/Local/Programs/Microsoft VS Code/bin/code.cmd",
            Path(r"C:\Program Files\Microsoft VS Code\bin\code.cmd"),
        ]
    elif IS_MAC:
        cands += [
            Path("/Applications/Visual Studio Code.app/Contents/Resources/app/bin/code"),
            HOME / "Applications/Visual Studio Code.app/Contents/Resources/app/bin/code",
        ]
    else:
        cands += [Path("/usr/bin/code"), Path("/usr/local/bin/code"), HOME / ".local/bin/code"]
    for cand in cands:
        if cand.exists():
            return str(cand)
    return None


def vscode_user_dir():
    if IS_WIN:
        return HOME / "AppData/Roaming/Code/User"
    if IS_MAC:
        return HOME / "Library/Application Support/Code/User"
    return HOME / ".config/Code/User"


def install_vscode():
    banner("VS Code integration (file icons + run button)")
    code = find_code()
    if not code:
        warn(
            "VS Code not found – syntax highlighting + file icons will be "
            "picked up automatically if you rerun setup after installing VS Code."
        )
        return
    if not VSCODE_EXT.is_dir():
        warn(f"VS Code extension folder missing at {VSCODE_EXT}")
        return
    code_cmd = ["cmd", "/c", code] if (IS_WIN and code.lower().endswith((".cmd", ".bat"))) else [code]
    r = sh(code_cmd + ["--install-extension", str(VSCODE_EXT), "--force"])
    if r is None or r.returncode != 0:
        warn("could not install X++ VS Code extension")
        return
    r = sh(code_cmd + ["--install-extension", "formulahendry.code-runner", "--force"])
    if r is None or r.returncode != 0:
        warn("could not install Code Runner (Run button) – install 'Code Runner' manually if needed")

    udir = vscode_user_dir()
    udir.mkdir(parents=True, exist_ok=True)
    settings = udir / "settings.json"
    data = {}
    if settings.exists():
        try:
            data = json.loads(settings.read_text(encoding="utf-8"))
        except Exception:
            data = {}
    data.setdefault("workbench", {})["iconTheme"] = "xpp-file-icons"
    files = data.setdefault("files", {})
    files.setdefault("associations", {})["*.xp"] = "xpp"
    data.setdefault("code-runner.executorMap", {})[".xp"] = 'x run "$fullFileName"'
    data["code-runner.runInTerminal"] = True
    settings.write_text(json.dumps(data, indent=2), encoding="utf-8")
    note("VS Code extension installed: syntax highlighting, X++ file icons, Run button.")


# --------------------------------------------------------------------------
# 5. OS file icons
# --------------------------------------------------------------------------
def register_windows_icons():
    if not IS_WIN:
        return
    try:
        import winreg
    except ImportError:
        return
    banner("Windows file-type icons")
    base = r"Software\Classes"
    ico = str(ICONS / "xpp.ico")
    pyw_cand = Path(sys.executable).with_name("pythonw.exe")
    pythonw = str(pyw_cand) if pyw_cand.exists() else sys.executable
    code = find_code()

    def setv(sub, name, val):
        k = winreg.CreateKey(winreg.HKEY_CURRENT_USER, base + "\\" + sub)
        winreg.SetValueEx(k, name, 0, winreg.REG_SZ, val)
        winreg.CloseKey(k)

    setv(".xp", "", "XppSourceFile")
    if (ICONS / "xpp.ico").exists():
        setv(r"XppSourceFile\DefaultIcon", "", ico)
    setv(r"XppSourceFile\shell\run", "", "Run with X++")
    setv(r"XppSourceFile\shell\run\command", "", 'cmd /c x run "%1"')
    setv(r"XppSourceFile\shell\edit", "", "Edit in Xite")
    setv(r"XppSourceFile\shell\edit\command", "", f'"{pythonw}" "{ROOT / "xite.py"}" "%1"')
    if code:
        setv(r"XppSourceFile\shell\open\command", "", f'"{code}" "%1"')
    note("registered: .xp files now show the X++ logo in Explorer")


def install_linux_icons():
    if IS_WIN or IS_MAC:
        return
    banner("Linux file icon registration")
    share = HOME / ".local" / "share"
    mime_dir = share / "mime" / "packages"
    icon_base = share / "icons" / "hicolor"
    apps = share / "applications"
    for d in (mime_dir, apps):
        d.mkdir(parents=True, exist_ok=True)
    (mime_dir / "xpp.xml").write_text(
        textwrap.dedent("""\
        <?xml version="1.0" encoding="UTF-8"?>
        <mime-info xmlns="http://www.freedesktop.org/standards/shared-mime-info">
          <mime-type type="application/x-xpp">
            <comment>X++ Source</comment>
            <glob pattern="*.xp"/>
          </mime-type>
        </mime-info>
    """),
        encoding="utf-8",
    )
    for n in ("16", "32", "48", "64", "128", "256", "512"):
        src_icon = ICONS / f"xpp-logo-{n}.png"
        if src_icon.exists():
            d = icon_base / f"{n}x{n}" / "apps"
            d.mkdir(parents=True, exist_ok=True)
            shutil.copy2(src_icon, d / "xpp.png")
    (apps / "xpp.desktop").write_text(
        textwrap.dedent("""\
        [Desktop Entry]
        Type=Application
        Name=X++ Runner
        Comment=Run X++ pseudocode
        Exec=x run %F
        Icon=xpp
        Terminal=true
        MimeType=application/x-xpp;
        Categories=Development;
    """),
        encoding="utf-8",
    )
    for tool, args in (
        ("update-mime-database", [str(share / "mime")]),
        ("gtk-update-icon-cache", ["-f", str(icon_base)]),
    ):
        if shutil.which(tool):
            sh([tool] + args, echo=False)
    if shutil.which("xdg-mime"):
        sh(["xdg-mime", "default", "xpp.desktop", "application/x-xpp"], echo=False)
    note(".xp files registered with X++ logo in supported file managers")


def install_macos_app():
    if not IS_MAC:
        return
    banner("macOS file-type icons")
    app = HOME / "Applications" / "X++ Files.app"
    res = app / "Contents" / "Resources"
    mac = app / "Contents" / "MacOS"
    for d in (res, mac):
        d.mkdir(parents=True, exist_ok=True)
    if (ICONS / "xpp.icns").exists():
        (res / "xpp.icns").write_bytes((ICONS / "xpp.icns").read_bytes())
    if (ICONS / "xpp-logo-256.png").exists():
        (res / "xpp.png").write_bytes((ICONS / "xpp-logo-256.png").read_bytes())
    (mac / "XPlusPlus").write_text('#!/bin/sh\nexec x run "$@"\n', encoding="utf-8")
    (mac / "XPlusPlus").chmod(0o755)
    (app / "Contents" / "Info.plist").write_text(
        textwrap.dedent("""\
        <?xml version="1.0" encoding="UTF-8"?>
        <!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN"
          "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
        <plist version="1.0">
        <dict>
          <key>CFBundleIdentifier</key><string>com.atomsoftware.xpp</string>
          <key>CFBundleName</key><string>X++ Files</string>
          <key>CFBundleDisplayName</key><string>X++ Files</string>
          <key>CFBundleExecutable</key><string>XPlusPlus</string>
          <key>CFBundleIconFile</key><string>xpp</string>
          <key>CFBundlePackageType</key><string>APPL</string>
          <key>CFBundleDocumentTypes</key>
          <array>
            <dict>
              <key>CFBundleTypeExtensions</key><array><string>xp</string></array>
              <key>CFBundleTypeName</key><string>X++ Source</string>
              <key>CFBundleTypeRole</key><string>Editor</string>
              <key>LSHandlerRank</key><string>Alternate</string>
            </dict>
          </array>
        </dict>
        </plist>
    """),
        encoding="utf-8",
    )
    lsreg = Path(
        "/System/Library/Frameworks/CoreServices.framework/Frameworks/"
        "LaunchServices.framework/Support/lsregister"
    )
    if lsreg.exists():
        sh([str(lsreg), "-f", str(app)], echo=False)
        sh(["killall", "Finder"], check=False, echo=False)
    if shutil.which("duti"):
        sh(["duti", "-s", "com.atomsoftware.xpp", "xp", "all"], echo=False)
    note("macOS handler app 'X++ Files' registered (Finder shows the logo for .xp)")


# --------------------------------------------------------------------------
# 6. Post-install verification
# --------------------------------------------------------------------------
def verify_install():
    banner("verifying installation")
    env = os.environ.copy()
    env["PYTHONPATH"] = str(ROOT) + os.pathsep + env.get("PYTHONPATH", "")
    r = sh([sys.executable, "-m", "xpp_core.cli", "run", str(ROOT / "examples" / "hello.xp")], env=env, echo=False)
    if r is not None and r.returncode == 0:
        note("self-test passed (examples/hello.xp)")
    else:
        warn("self-test returned non-zero exit code")


# --------------------------------------------------------------------------
# main
# --------------------------------------------------------------------------
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--all", action="store_true", help="run every step")
    ap.add_argument("--no-vscode", action="store_true")
    args = ap.parse_args()

    print(f"\nX++ v{VERSION} universal setup   (repo: {ROOT})")
    print("Platform: " + platform.platform())

    install_python_pkg()

    # Build from source if possible, or fall back to valid prebuilt binary
    built = build_native()
    if built or find_existing_xppvm():
        install_binary()
    else:
        warn("xppvm not built and no prebuilt binary found – XCOM/XITR still work; ZJIT needs g++/clang")

    if not args.no_vscode:
        install_vscode()

    if IS_WIN:
        register_windows_icons()
    elif IS_MAC:
        install_macos_app()
    else:
        install_linux_icons()

    verify_install()

    banner("DONE")
    print("""
  Everything is set up. Now:

    1. Write X++ pseudocode in any editor (VS Code, Notepad, anything):
             out "hello world"
       (save as  hello.xp )

    2. Run it:
             x run hello.xp          <- native VM (ZITR) or XITR fallback
             x run hello.xp --mode ZJIT   <- fastest (native AOT)

       In VS Code: open the folder, press the Code Runner play button.
       .xp files now show the X++ logo in VS Code / Explorer / Finder.
""")


if __name__ == "__main__":
    main()
