; Script Inno Setup per SoundGrab
#define NomeApp "SoundGrab"
#define Versione "1.1"

[Setup]
AppName={#NomeApp}
AppVersion={#Versione}
DefaultDirName={autopf}\{#NomeApp}
DefaultGroupName={#NomeApp}
OutputDir=installer
OutputBaseFilename=SoundGrab Setup
SetupIconFile=icona.ico
Compression=lzma2
SolidCompression=yes
WizardStyle=modern
PrivilegesRequired=lowest
PrivilegesRequiredOverridesAllowed=dialog
UninstallDisplayIcon={app}\SoundGrab.exe

[Languages]
Name: "italiano"; MessagesFile: "compiler:Languages\Italian.isl"; LicenseFile: "avviso_it.txt"
Name: "english"; MessagesFile: "compiler:Default.isl"; LicenseFile: "avviso_en.txt"
Name: "romana"; MessagesFile: "Romanian.isl"; LicenseFile: "avviso_ro.txt"

[CustomMessages]
italiano.DesktopIcon=Crea un collegamento sul Desktop
italiano.Shortcuts=Collegamenti:
italiano.Uninstall=Disinstalla %1
italiano.Launch=Avvia %1
english.DesktopIcon=Create a Desktop shortcut
english.Shortcuts=Shortcuts:
english.Uninstall=Uninstall %1
english.Launch=Launch %1
romana.DesktopIcon=Creează o scurtătură pe Desktop
romana.Shortcuts=Scurtături:
romana.Uninstall=Dezinstalează %1
romana.Launch=Pornește %1

[Tasks]
Name: "desktopicon"; Description: "{cm:DesktopIcon}"; GroupDescription: "{cm:Shortcuts}"

[Files]
Source: "dist\SoundGrab\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs

[Icons]
Name: "{group}\{#NomeApp}"; Filename: "{app}\SoundGrab.exe"
Name: "{group}\{cm:Uninstall,{#NomeApp}}"; Filename: "{uninstallexe}"
Name: "{autodesktop}\{#NomeApp}"; Filename: "{app}\SoundGrab.exe"; Tasks: desktopicon

[Run]
Filename: "{app}\SoundGrab.exe"; Description: "{cm:Launch,{#NomeApp}}"; Flags: nowait postinstall skipifsilent
