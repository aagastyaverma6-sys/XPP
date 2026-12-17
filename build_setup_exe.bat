@echo off
cd /d "%~dp0"
echo [X++] Building setup.exe (GUI installer)...
python -m pip install --quiet pyinstaller
python -m PyInstaller --onefile --windowed --name setup --icon=icons\xpp.ico --add-data "tools;tools" --add-data "icons;icons" --add-data "examples;examples" --add-data "xpp_core;xpp_core" --add-data "native;native" --add-data "vscode;vscode" --add-data "pyproject.toml;." --add-data "xite.py;." --add-data "x_engine.py;." tools\xpp_setup_gui.py
if exist dist\setup.exe copy /Y dist\setup.exe setup.exe >nul
if exist setup.exe echo [OK] Built setup.exe!
