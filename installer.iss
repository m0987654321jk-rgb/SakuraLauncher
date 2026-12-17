[Setup]
AppName=Sakura Launcher
AppVersion=2.0
DefaultDirName={autopf}\SakuraLauncher
DefaultGroupName=Sakura Launcher
DisableDirPage=no
OutputBaseFilename=SakuraLauncher_Setup
SetupIconFile=assets\icon.ico
Compression=lzma2
OutputDir=installer
[Files]
Source: "dist\SakuraLauncher.exe"; DestDir: "{app}"; Flags: ignoreversion
[Icons]
Name: "{group}\Sakura Launcher"; Filename: "{app}\SakuraLauncher.exe"
Name: "{autodesktop}\Sakura Launcher"; Filename: "{app}\SakuraLauncher.exe"
[Run]
Filename: "{app}\SakuraLauncher.exe"; Description: "Запустить лаунчер"; Flags: nowait postinstall skipifsilent
