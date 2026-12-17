@echo off
chcp 65001 >nul
call build_exe.bat nopause
set ISCC="%ProgramFiles(x86)%\Inno Setup 6\ISCC.exe"
if not exist %ISCC% set ISCC="%LocalAppData%\Programs\Inno Setup 6\ISCC.exe"
if not exist %ISCC% (
  echo Не найден Inno Setup 6. Скачай: https://jrsoftware.org/isdl.php и запусти снова.
  pause & exit /b 1
)
%ISCC% installer.iss
echo.
echo ГОТОВО! Отправляй другу файл: installer\SakuraLauncher_Setup.exe
pause
