@echo off
pip install -r requirements.txt pyinstaller
pyinstaller --noconsole --onefile --name SakuraLauncher --icon assets\icon.ico --collect-all customtkinter --add-data "mods;mods" --add-data "assets;assets" launcher.py
echo.
echo Готово: dist\SakuraLauncher.exe
echo Хочешь установщик с выбором диска? Установи Inno Setup и запусти build_installer.bat
pause
