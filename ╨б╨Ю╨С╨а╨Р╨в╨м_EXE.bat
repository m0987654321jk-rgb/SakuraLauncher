@echo off
chcp 65001 >nul
cd /d "%~dp0"
title Сборка Sakura Launcher в .exe
echo ================================================
echo   Sakura Launcher - получаем готовый .exe файл
echo ================================================
echo Папка: %cd%
for /f "usebackq tokens=*" %%a in (`findstr /B /C:"APP, VERSION" launcher.py`) do echo Собираем из файла: %%a
echo.
python --version >nul 2>nul
if errorlevel 1 (
  echo Python не найден. Устанавливаю через winget...
  winget install -e --id Python.Python.3.12 --accept-package-agreements --accept-source-agreements
  echo.
  echo Python установлен. ЗАКРОЙ это окно и запусти этот файл ЕЩЁ РАЗ.
  pause
  exit /b
)
echo Удаляю старые сборки...
if exist build rmdir /s /q build
if exist dist rmdir /s /q dist
if exist SakuraLauncher.spec del /f /q SakuraLauncher.spec
if exist SakuraLauncher.exe del /f /q SakuraLauncher.exe
python -m pip install --upgrade pip
python -m pip install -r requirements.txt pyinstaller
python -m PyInstaller --noconfirm --clean --noconsole --onefile --name SakuraLauncher --icon assets\icon.ico --collect-all customtkinter --collect-all pygame --add-data "mods;mods" --add-data "assets;assets" launcher.py
if errorlevel 1 (
  echo.
  echo ОШИБКА: сборка не удалась. Скопируй текст выше и отправь мне.
  pause
  exit /b 1
)
if not exist dist\SakuraLauncher.exe (
  echo.
  echo ОШИБКА: .exe не появился. Скопируй текст выше и отправь мне.
  pause
  exit /b 1
)
copy /y dist\SakuraLauncher.exe SakuraLauncher.exe >nul
echo.
echo ГОТОВО! Новый файл SakuraLauncher.exe лежит рядом с этим файлом.
echo Версию смотри слева в лаунчере под логотипом.
explorer /select,"%~dp0SakuraLauncher.exe"
pause
