@echo off
chcp 65001 >nul
cd /d "%~dp0"
if exist build rmdir /s /q build
if exist dist rmdir /s /q dist
if exist SakuraLauncher.spec del /f /q SakuraLauncher.spec
python -m pip install -r requirements.txt pyinstaller
python -m PyInstaller --noconfirm --clean --noconsole --onefile --name SakuraLauncher --icon assets\icon.ico --collect-all customtkinter --collect-all pygame --add-data "mods;mods" --add-data "assets;assets" launcher.py
if errorlevel 1 exit /b 1
echo.
echo Готово: dist\SakuraLauncher.exe
if "%1"=="nopause" exit /b 0
pause
