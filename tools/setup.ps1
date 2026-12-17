# ============================================================================
#  X++ v0.4.9 - Bulletproof Windows Setup (PowerShell)
#  Invoked by setup.bat (or directly via: powershell -ExecutionPolicy Bypass -File tools\setup.ps1)
# ============================================================================
$ErrorActionPreference = "Continue"
$Root = Split-Path -Parent $PSScriptRoot
Set-Location $Root

Write-Host ""
Write-Host "============================================================" -ForegroundColor Cyan
Write-Host "       X++ v0.4.9  -  AUTO SETUP  (Windows)" -ForegroundColor Cyan
Write-Host "============================================================" -ForegroundColor Cyan
Write-Host ""

$isAdmin = ([Security.Principal.WindowsPrincipal][Security.Principal.WindowsIdentity]::GetCurrent()).IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)
if ($isAdmin) {
    Write-Host " [+] Administrator privileges detected."
} else {
    Write-Host " [i] Running without admin - OK. User-level install."
}

$hasWinget = $null -ne (Get-Command winget -ErrorAction SilentlyContinue)
[Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12

function Find-Python39 {
    $candidates = @()
    foreach ($cmdName in @("py", "python", "python3")) {
        $cmd = Get-Command $cmdName -ErrorAction SilentlyContinue
        if ($cmd) { $candidates += $cmd.Source }
    }
    $candidates += @(
        "$env:LOCALAPPDATA\Programs\Python\Launcher\py.exe",
        "$env:LOCALAPPDATA\Programs\Python\Python313\python.exe",
        "$env:LOCALAPPDATA\Programs\Python\Python312\python.exe",
        "$env:LOCALAPPDATA\Programs\Python\Python311\python.exe",
        "$env:LOCALAPPDATA\Programs\Python\Python310\python.exe",
        "C:\Python313\python.exe",
        "C:\Python312\python.exe",
        "C:\Python311\python.exe"
    )
    foreach ($p in ($candidates | Select-Object -Unique)) {
        if (Test-Path $p) {
            try {
                $exe = & $p -c "import sys; sys.exit(0 if sys.version_info >= (3, 9) else 1)" 2>$null
                if ($LASTEXITCODE -eq 0) {
                    $resolved = & $p -c "import sys; print(sys.executable)" 2>$null
                    if ($resolved) {
                        $resolvedPath = ($resolved | Select-Object -First 1).ToString().Trim()
                        if ($resolvedPath -and (Test-Path $resolvedPath)) { return $resolvedPath }
                    }
                    return $p
                }
            } catch {}
        }
    }
    return $null
}

function Refresh-EnvPath {
    $machine = [Environment]::GetEnvironmentVariable("Path", "Machine")
    $user = [Environment]::GetEnvironmentVariable("Path", "User")
    $env:Path = @($machine, $user) -join ";"
}

# 1) Python 3.9+
Write-Host ""
Write-Host " [1/4]  Python 3.9+"
$PythonCmd = Find-Python39
if (-not $PythonCmd -and $hasWinget) {
    Write-Host " [X++] Python not found - installing Python 3.12 via winget..."
    winget install -e --id Python.Python.3.12 --accept-package-agreements --accept-source-agreements | Out-Null
    Refresh-EnvPath
    $PythonCmd = Find-Python39
}
if (-not $PythonCmd) {
    Write-Host " [X++] Downloading official Python 3.12 installer..."
    $pyInstaller = Join-Path $env:TEMP "xpp-python-setup.exe"
    try {
        Invoke-WebRequest -Uri "https://www.python.org/ftp/python/3.12.7/python-3.12.7-amd64.exe" -OutFile $pyInstaller -UseBasicParsing
        if (Test-Path $pyInstaller) {
            Start-Process -FilePath $pyInstaller -ArgumentList "/quiet InstallAllUsers=0 PrependPath=1 Include_launcher=1 Include_pip=1" -Wait
            Remove-Item $pyInstaller -Force -ErrorAction SilentlyContinue
        }
    } catch {
        Write-Host " [!] Could not download Python installer: $_"
    }
    Refresh-EnvPath
    $PythonCmd = Find-Python39
}
if (-not $PythonCmd) {
    Write-Host " [X] Python 3.9+ still missing. Install from https://www.python.org and rerun." -ForegroundColor Red
    exit 1
}
Write-Host " [+] Python: $PythonCmd"

# 2) VS Code
Write-Host ""
Write-Host " [2/4]  VS Code"
$CodeCmd = $null
$codeInPath = Get-Command code -ErrorAction SilentlyContinue
if ($codeInPath) { $CodeCmd = $codeInPath.Source }
if (-not $CodeCmd) {
    foreach ($p in @(
        "$env:LOCALAPPDATA\Programs\Microsoft VS Code\bin\code.cmd",
        "$env:ProgramFiles\Microsoft VS Code\bin\code.cmd"
    )) {
        if (Test-Path $p) { $CodeCmd = $p; break }
    }
}
if (-not $CodeCmd -and $hasWinget) {
    Write-Host " [X++] VS Code not found - installing via winget..."
    winget install -e --id Microsoft.VisualStudioCode --accept-package-agreements --accept-source-agreements | Out-Null
    Refresh-EnvPath
    foreach ($p in @(
        "$env:LOCALAPPDATA\Programs\Microsoft VS Code\bin\code.cmd",
        "$env:ProgramFiles\Microsoft VS Code\bin\code.cmd"
    )) {
        if (Test-Path $p) { $CodeCmd = $p; break }
    }
}
if ($CodeCmd) {
    Write-Host " [+] VS Code: $CodeCmd"
} else {
    Write-Host " [i] VS Code not found - rerun setup anytime after installing it."
}

# 3a) Prebuilt xppvm.exe
Write-Host ""
Write-Host " [3a/4] Prebuilt xppvm (download)"
$buildDir = Join-Path $Root "build"
if (-not (Test-Path $buildDir)) { New-Item -ItemType Directory -Path $buildDir -Force | Out-Null }
$xppvmExe = Join-Path $buildDir "xppvm.exe"

if (-not (Test-Path $xppvmExe)) {
    Write-Host " [X++] Trying prebuilt binary from GitHub Releases..."
    try {
        $ProgressPreference = "SilentlyContinue"
        Invoke-WebRequest -Uri "https://github.com/aagastyaverma6-sys/XPP/releases/latest/download/xppvm.exe" -OutFile $xppvmExe -UseBasicParsing
        $bytes = [IO.File]::ReadAllBytes($xppvmExe)
        if ($bytes.Length -lt 1024 -or $bytes[0] -ne 77 -or $bytes[1] -ne 90) {
            Remove-Item $xppvmExe -Force -ErrorAction SilentlyContinue
        }
    } catch {
        Remove-Item $xppvmExe -Force -ErrorAction SilentlyContinue
    }
    if (Test-Path $xppvmExe) {
        Write-Host " [+] Prebuilt xppvm.exe downloaded - no compile needed"
        $rtSrc = Join-Path $Root "native\zjit_runtime.hpp"
        $rtDst = Join-Path $buildDir "zjit_runtime.hpp"
        if ((Test-Path $rtSrc) -and -not (Test-Path $rtDst)) {
            Copy-Item $rtSrc $rtDst -Force
        }
    } else {
        Write-Host " [i] No prebuilt download available - will compile if g++ is present"
    }
} else {
    Write-Host " [+] Prebuilt xppvm.exe already present"
}

# 3) C++ compiler (g++)
Write-Host ""
Write-Host " [3/4]  C++ compiler (g++)"
$Gxx = $null
$gxxInPath = Get-Command g++ -ErrorAction SilentlyContinue
if ($gxxInPath) { $Gxx = $gxxInPath.Source }
if (-not $Gxx) {
    foreach ($p in @(
        "C:\msys64\mingw64\bin\g++.exe",
        "C:\msys64\ucrt64\bin\g++.exe",
        "C:\MinGW\bin\g++.exe",
        "C:\ProgramData\chocolatey\bin\g++.exe"
    )) {
        if (Test-Path $p) { $Gxx = $p; break }
    }
}
if (-not $Gxx -and $hasWinget) {
    Write-Host " [X++] Installing MinGW-w64 g++ via MSYS2..."
    winget install -e --id MSYS2.MSYS2 --accept-package-agreements --accept-source-agreements | Out-Null
    if (Test-Path "C:\msys64\usr\bin\bash.exe") {
        Write-Host " [X++] Installing gcc package inside MSYS2..."
        & "C:\msys64\usr\bin\bash.exe" -lc "pacman -Sy --needed --noconfirm mingw-w64-x86_64-gcc" | Out-Null
        foreach ($p in @("C:\msys64\mingw64\bin\g++.exe", "C:\msys64\ucrt64\bin\g++.exe")) {
            if (Test-Path $p) { $Gxx = $p; break }
        }
    }
}
if ($Gxx) {
    Write-Host " [+] g++: $Gxx"
} else {
    Write-Host " [i] no g++ yet - XCOM/XITR still work; ZJIT needs it."
}

# 4) Universal Python Setup
Write-Host ""
Write-Host " [4/4]  Installing X++ (VM, commands, icons, VS Code)..."
$setupPy = Join-Path $Root "tools\xpp_setup.py"
if ($args.Count -gt 0) {
    & $PythonCmd $setupPy @args
} else {
    & $PythonCmd $setupPy "--all"
}
$rc = $LASTEXITCODE
if ($rc -ne 0) {
    Write-Host ""
    Write-Host " [X] Setup hit an error (exit code $rc)." -ForegroundColor Red
    exit $rc
}

Write-Host ""
Write-Host "============================================================" -ForegroundColor Green
Write-Host "   DONE! Open a NEW terminal and type:" -ForegroundColor Green
Write-Host ""
Write-Host "       x run examples\hello.xp"
Write-Host "       x run examples\fib_fast.xp --mode ZJIT"
Write-Host ""
Write-Host "   VS Code: open this folder, play button = Run."
Write-Host "   .xp files now show the X++ logo."
Write-Host "============================================================" -ForegroundColor Green
exit 0
