#define MyAppName "Ozanlar Odası – Kültür Arşivi"
#define MyAppVersion "1.0"
#define MyAppPublisher "Ozanlar Odası"
#define MyAppExeName "OzanlarOdasi.exe"

[Setup]
AppId={{D3F9A8F1-91D5-4A0C-9D37-3A6B0D8B1F10}
AppName={#MyAppName}
AppVersion={#MyAppVersion}
AppPublisher={#MyAppPublisher}
DefaultDirName={autopf}\Ozanlar Odası
DefaultGroupName={#MyAppName}
OutputDir=Output
OutputBaseFilename=OzanlarOdasi_Kurulum_1_0
Compression=lzma
SolidCompression=yes
WizardStyle=modern
PrivilegesRequired=lowest
UninstallDisplayIcon={app}\{#MyAppExeName}

[Files]
Source: "dist\OzanlarOdasi.exe"; DestDir: "{app}"; Flags: ignoreversion

[Icons]
Name: "{autoprograms}\Ozanlar Odası – Kültür Arşivi"; Filename: "{app}\{#MyAppExeName}"
Name: "{autodesktop}\Ozanlar Odası – Kültür Arşivi"; Filename: "{app}\{#MyAppExeName}"; Tasks: desktopicon

[Tasks]
Name: "desktopicon"; Description: "Masaüstü kısayolu oluştur"; GroupDescription: "Ek seçenekler:"

[Run]
Filename: "{app}\{#MyAppExeName}"; Description: "Ozanlar Odası'nı şimdi başlat"; Flags: nowait postinstall skipifsilent
