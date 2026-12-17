@echo off
cd /d "%~dp0"
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0tools\setup.ps1" %*
set "RC=%ERRORLEVEL%"
if not "%RC%"=="0" echo.
exit /b %RC%
