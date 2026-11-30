; Inno Setup script: turns dist\SnapDoc\ into a normal Windows installer, SnapDoc-Setup.exe.
; Build (after PyInstaller):   iscc /DAppVersion=0.2.0 packaging\installer.iss
; Installs for the current user only, so no administrator rights are needed.

#ifndef AppVersion
  #define AppVersion "0.0.0"
#endif

[Setup]
; AppId identifies SnapDoc to Windows; keep it the same forever so updates replace the old version.
AppId={{6C1B7E7A-3F2D-4C55-9B8E-5D0A9E1C2F41}
AppName=SnapDoc
AppVersion={#AppVersion}
AppVerName=SnapDoc {#AppVersion}
AppPublisher=SnapDoc
DefaultDirName={autopf}\SnapDoc
DefaultGroupName=SnapDoc
DisableProgramGroupPage=yes
PrivilegesRequired=lowest
OutputDir=..\dist
OutputBaseFilename=SnapDoc-Setup-{#AppVersion}
SetupIconFile=..\build\snapdoc\SnapDoc.ico
UninstallDisplayIcon={app}\SnapDoc.exe
Compression=lzma2/max
SolidCompression=yes
WizardStyle=modern
ArchitecturesInstallIn64BitMode=x64compatible

[Tasks]
Name: "desktopicon"; Description: "Create a desktop shortcut"; Flags: unchecked

[Files]
Source: "..\dist\SnapDoc\*"; DestDir: "{app}"; Flags: recursesubdirs createallsubdirs ignoreversion

[Icons]
Name: "{autoprograms}\SnapDoc"; Filename: "{app}\SnapDoc.exe"
Name: "{autodesktop}\SnapDoc"; Filename: "{app}\SnapDoc.exe"; Tasks: desktopicon

[Run]
Filename: "{app}\SnapDoc.exe"; Description: "Start SnapDoc now"; Flags: nowait postinstall skipifsilent
