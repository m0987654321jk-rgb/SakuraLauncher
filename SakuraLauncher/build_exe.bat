@echo off
chcp 65001 >nul
python -m pip install -r requirements.txt pyinstaller
pyinstaller --noconfirm --noconsole --onefile --name SakuraLauncher --icon assets\icon.ico --collect-all customtkinter --collect-all pygame --add-data "mods;mods" --add-data "assets;assets" launcher.py
echo.
echo Готово: dist\SakuraLauncher.exe
if "%1"=="nopause" exit /b 0
pause
