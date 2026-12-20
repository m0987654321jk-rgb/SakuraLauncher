@echo off
chcp 65001 >nul
cd /d "%~dp0"
title Сборка Sakura Launcher в .exe
echo ================================================
echo   Sakura Launcher - получаем готовый .exe файл
echo ================================================
python --version >nul 2>nul
if errorlevel 1 (
  echo Python не найден. Устанавливаю через winget...
  winget install -e --id Python.Python.3.12 --accept-package-agreements --accept-source-agreements
  echo.
  echo Python установлен. ЗАКРОЙ это окно и запусти этот файл ЕЩЁ РАЗ.
  pause
  exit /b
)
python -m pip install --upgrade pip
python -m pip install -r requirements.txt pyinstaller
python -m PyInstaller --noconfirm --noconsole --onefile --name SakuraLauncher --icon assets\icon.ico --collect-all customtkinter --collect-all pygame --add-data "mods;mods" --add-data "assets;assets" launcher.py
if not exist dist\SakuraLauncher.exe (
  echo.
  echo ОШИБКА: .exe не собрался. Сфотографируй/скопируй текст выше и отправь мне.
  pause
  exit /b 1
)
copy /y dist\SakuraLauncher.exe SakuraLauncher.exe >nul
echo.
echo ГОТОВО! Файл SakuraLauncher.exe лежит рядом с этим файлом.
explorer /select,"%~dp0SakuraLauncher.exe"
pause
