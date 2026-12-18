#define MyApp "Sakura Launcher"
[Setup]
AppName={#MyApp}
AppVersion=2.1
AppPublisher=Sakura
DefaultDirName={autopf}\SakuraLauncher
DefaultGroupName={#MyApp}
DisableDirPage=no
DisableProgramGroupPage=yes
PrivilegesRequired=lowest
PrivilegesRequiredOverridesAllowed=dialog
OutputBaseFilename=SakuraLauncher_Setup
OutputDir=installer
SetupIconFile=assets\icon.ico
UninstallDisplayIcon={app}\SakuraLauncher.exe
Compression=lzma2
SolidCompression=yes
WizardStyle=modern

[Languages]
Name: "russian"; MessagesFile: "compiler:Languages\Russian.isl"
Name: "english"; MessagesFile: "compiler:Default.isl"

[Tasks]
Name: "desktopicon"; Description: "Создать ярлык на рабочем столе"; Flags: checkedonce

[Files]
Source: "dist\SakuraLauncher.exe"; DestDir: "{app}"; Flags: ignoreversion

[Icons]
Name: "{group}\{#MyApp}"; Filename: "{app}\SakuraLauncher.exe"
Name: "{autodesktop}\{#MyApp}"; Filename: "{app}\SakuraLauncher.exe"; Tasks: desktopicon

[Run]
Filename: "{app}\SakuraLauncher.exe"; Description: "Запустить Sakura Launcher"; Flags: nowait postinstall skipifsilent
