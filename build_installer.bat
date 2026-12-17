@echo off
call build_exe.bat
"%ProgramFiles(x86)%\Inno Setup 6\ISCC.exe" installer.iss
echo Установщик: installer\SakuraLauncher_Setup.exe (в нём можно выбрать любой диск)
pause
