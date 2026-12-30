@echo off
REM ============================================================
REM  X++ v0.5.2 - Build the native VM (xppvm.exe) on Windows
REM  Requires: MinGW-w64 g++ (or clang++) in PATH
REM  Build:    build\xppvm.exe  (+ zjit_runtime.hpp next to it)
REM ============================================================
setlocal
cd /d "%~dp0"

where g++ >nul 2>&1
if not errorlevel 1 goto :have_gxx
if exist "C:\msys64\mingw64\bin\g++.exe" set "PATH=C:\msys64\mingw64\bin;%PATH%"
if exist "C:\msys64\ucrt64\bin\g++.exe" set "PATH=C:\msys64\ucrt64\bin;%PATH%"
if exist "C:\mingw64\bin\g++.exe" set "PATH=C:\mingw64\bin;%PATH%"
where g++ >nul 2>&1
if not errorlevel 1 goto :have_gxx

echo [X++] g++ not found. Install MinGW-w64 and retry.
exit /b 1

:have_gxx
if not exist build mkdir build

echo [X++] Compiling native VM xppvm.exe...
g++ -O2 -std=c++17 -static -static-libgcc -static-libstdc++ -o build\xppvm.exe ^
  native\xpp_main.cpp native\xpp_parse.cpp native\xpp_codegen.cpp ^
  native\xpp_vm.cpp native\xpp_values.cpp native\xpp_nativegen.cpp -lgdi32 -luser32

if errorlevel 1 goto :build_fail

copy /Y native\zjit_runtime.hpp build\zjit_runtime.hpp >nul
copy /Y native\xpp_gamex.hpp build\xpp_gamex.hpp >nul
copy /Y native\xpp_json.hpp build\xpp_json.hpp >nul
echo [X++] Build OK: build\xppvm.exe
echo [X++] Add %~dp0build to PATH, or set XPP_NATIVE_DIR=%~dp0build
endlocal
exit /b 0

:build_fail
echo [X++] Build FAILED.
exit /b 1
