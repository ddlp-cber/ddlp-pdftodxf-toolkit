; =====================================================
; Fichier : setup.iss
; Créé le : 2026-11-27
; Auteur : Cyril Bertez
; Dernière modif : 2026-11-29
; Modifié par : Cyril Bertez
; Version : 1.1.0
; Modifications :
; - 2026-11-29 : Version de fichier de l'installateur (VersionInfoVersion) - CB
; - 2026-11-29 : Nom public DDLP pdf2dxf Toolkit (AppId, exécutable et dossier de données conservés) - CB
; - 2026-11-27 : Installateur Inno Setup 7 de PDF 2 DXF Toolkit (licence AGPL, contrôle WebView2) - CB
; =====================================================
; Paramètres attendus (passés par build.ps1) : /DAppVersion=... /DBundleDir=...

#define AppName "DDLP pdf2dxf Toolkit"
; Ancien nom public : sert à retirer les anciens raccourcis lors d'une mise à niveau.
#define OldAppName "PDF 2 DXF Toolkit"
#define AppExe "DDLP-PDFtoDXF-Toolkit.exe"

[Setup]
AppId={{929D8D67-E12A-4D15-B1F3-4F76A563D1D1}
AppName={#AppName}
AppVersion={#AppVersion}
AppPublisher=DDLP Lab
VersionInfoVersion={#AppVersion}.0
VersionInfoDescription={#AppName} Setup
AppPublisherURL=https://ddlp.ovh/
AppSupportURL=https://ddlp.ovh/contact/
; Une mise à niveau garde le dossier d'installation déjà choisi (même AppId) : seul un nouveau poste utilise ce nom.
DefaultDirName={localappdata}\Programs\{#AppName}
DisableProgramGroupPage=yes
PrivilegesRequired=lowest
ArchitecturesAllowed=x64os
ArchitecturesInstallIn64BitMode=x64os
MinVersion=10.0.19045
UninstallDisplayIcon={app}\{#AppExe}
SetupIconFile=pdftodxf-toolkit.ico
Compression=lzma2
SolidCompression=yes
WizardStyle=modern
ShowLanguageDialog=yes

; Licence AGPL-3.0 : seul le texte anglais officiel fait foi, il est affiché dans toutes les langues.
[Languages]
Name: "french"; MessagesFile: "compiler:Languages\French.isl"; LicenseFile: "{#BundleDir}\LICENSE.txt"
Name: "english"; MessagesFile: "compiler:Default.isl"; LicenseFile: "{#BundleDir}\LICENSE.txt"
Name: "german"; MessagesFile: "compiler:Languages\German.isl"; LicenseFile: "{#BundleDir}\LICENSE.txt"
Name: "polish"; MessagesFile: "compiler:Languages\Polish.isl"; LicenseFile: "{#BundleDir}\LICENSE.txt"

[CustomMessages]
french.OpenApp=Ouvrir %1
english.OpenApp=Open %1
german.OpenApp=%1 öffnen
polish.OpenApp=Otwórz %1
french.WebViewMissing=Microsoft Edge WebView2 est nécessaire. Installez le runtime depuis Microsoft, puis relancez cette installation.
english.WebViewMissing=Microsoft Edge WebView2 is required. Install the runtime from Microsoft, then run this installer again.
german.WebViewMissing=Microsoft Edge WebView2 wird benötigt. Installieren Sie die Laufzeitumgebung von Microsoft und starten Sie dieses Installationsprogramm erneut.
polish.WebViewMissing=Wymagany jest Microsoft Edge WebView2. Zainstaluj środowisko uruchomieniowe firmy Microsoft, a następnie ponownie uruchom ten instalator.

[Tasks]
Name: "desktopicon"; Description: "{cm:CreateDesktopIcon}"; GroupDescription: "{cm:AdditionalIcons}"

[Files]
Source: "{#BundleDir}\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs

[InstallDelete]
Type: files; Name: "{userprograms}\{#OldAppName}.lnk"
Type: files; Name: "{userdesktop}\{#OldAppName}.lnk"

[Icons]
Name: "{userprograms}\{#AppName}"; Filename: "{app}\{#AppExe}"; WorkingDir: "{app}"
Name: "{userdesktop}\{#AppName}"; Filename: "{app}\{#AppExe}"; WorkingDir: "{app}"; Tasks: desktopicon

[Run]
Filename: "{app}\{#AppExe}"; Description: "{cm:OpenApp,{#AppName}}"; Flags: nowait postinstall skipifsilent

; Journal de l'application (le dossier de données garde son nom d'origine, le dossier DDLP parent est conservé).
[UninstallDelete]
Type: filesandordirs; Name: "{localappdata}\DDLP\{#OldAppName}"

[Code]
function HasWebView2(RootKey: Integer): Boolean;
var
  Version: String;
begin
  Result := RegQueryStringValue(RootKey,
    'SOFTWARE\Microsoft\EdgeUpdate\Clients\{F3017226-FE2A-4295-8BDF-00C3A9A7E4C5}', 'pv', Version)
    and (Version <> '') and (Version <> '0.0.0.0');
end;

function InitializeSetup(): Boolean;
begin
  Result := HasWebView2(HKLM32) or HasWebView2(HKCU);
  if not Result then
    SuppressibleMsgBox(CustomMessage('WebViewMissing')
      + #13#10 + 'https://developer.microsoft.com/microsoft-edge/webview2/', mbError, MB_OK, IDOK);
end;
