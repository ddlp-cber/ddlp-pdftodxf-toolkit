# =====================================================
# Fichier : build.ps1
# Créé le : 2026-11-27
# Auteur : Cyril Bertez
# Dernière modif : 2026-11-29
# Modifié par : Cyril Bertez
# Version : 1.2.0
# Modifications :
# - 2026-11-29 : Propriétés de l'exécutable (nom public, éditeur DDLP Lab, version) via --version-file - CB
# - 2026-11-27 : Installateur Inno Setup 7 (setup.iss), options -BundleOnly et -IsccPath - CB
# - 2026-11-27 : Construction du dossier de l'application Windows (PyInstaller, WebView2), sans installateur - CB
# =====================================================

<#
.SYNOPSIS
Construit l'application Windows de DDLP pdf2dxf Toolkit (PyInstaller, onedir) puis son installateur (Inno Setup 7).

.DESCRIPTION
Environnement isolé dans build/venv-windows : le .venv de développement n'est pas modifié
(il peut être verrouillé par un `uv run pdftodxf` en cours).
Sorties : dist/windows/DDLP-PDFtoDXF-Toolkit/ (dossier) et dist/windows/DDLP-PDFtoDXF-Toolkit-<version>-Windows-x64-Setup.exe.

.PARAMETER BundleOnly
Construit seulement le dossier de l'application, sans installateur (Inno Setup n'est alors pas nécessaire).

.PARAMETER IsccPath
Chemin de ISCC.exe. Par défaut : Inno Setup 7 dans Program Files.
#>
[CmdletBinding()]
param(
    [switch]$BundleOnly,
    [string]$IsccPath = (Join-Path $env:ProgramFiles 'Inno Setup 7/ISCC.exe')
)

$ErrorActionPreference = 'Stop'
$root = (Resolve-Path (Join-Path $PSScriptRoot '../..')).Path
$name = 'DDLP-PDFtoDXF-Toolkit'

# Contrôle avant la construction : inutile de compiler le dossier si l'installateur est impossible.
if (-not $BundleOnly -and -not (Test-Path -LiteralPath $IsccPath -PathType Leaf)) {
    throw "Inno Setup 7 est introuvable : $IsccPath. Indiquez ISCC.exe avec -IsccPath, ou utilisez -BundleOnly."
}

function Invoke-Uv {
    # Les messages de progression de uv passent par stderr : ne pas les traiter comme des erreurs.
    # Fonction simple (sans param) : $args reçoit tels quels les arguments commençant par un tiret.
    $previous = $ErrorActionPreference
    $ErrorActionPreference = 'Continue'
    try {
        & uv @args | Out-Host
        return $LASTEXITCODE
    } finally {
        $ErrorActionPreference = $previous
    }
}

function Invoke-Iscc {
    $previous = $ErrorActionPreference
    $ErrorActionPreference = 'Continue'
    try {
        & $IsccPath @args | Out-Host
        return $LASTEXITCODE
    } finally {
        $ErrorActionPreference = $previous
    }
}

Push-Location -LiteralPath $root
$previousEnv = @{
    UV_PROJECT_ENVIRONMENT = $env:UV_PROJECT_ENVIRONMENT
    PYINSTALLER_CONFIG_DIR = $env:PYINSTALLER_CONFIG_DIR
    INNO_SETUP_DIR = $env:INNO_SETUP_DIR
}
try {
    $env:UV_PROJECT_ENVIRONMENT = Join-Path $root 'build/venv-windows'
    $env:PYINSTALLER_CONFIG_DIR = Join-Path $root 'build/windows-cache'
    # Les notices citent Inno Setup (outil de construction) seulement si l'installateur est fabriqué.
    $env:INNO_SETUP_DIR = if ($BundleOnly) { $null } else { Split-Path -Parent $IsccPath }
    $uvRun = @('run', '--locked', '--group', 'windows-build', '--python', '3.13')

    $ErrorActionPreference = 'Continue'
    $version = (& uv @uvRun python -c "from ddlp_pdftodxf import __version__; print(__version__)" 2>$null)
    $versionCode = $LASTEXITCODE
    $ErrorActionPreference = 'Stop'
    if ($versionCode -ne 0 -or -not $version) { throw 'Impossible de déterminer la version du projet.' }
    Write-Output "Version : $version"

    if ((Invoke-Uv @uvRun python outils/generer_notices.py --livrable) -ne 0) {
        throw 'Impossible de préparer les notices des composants.'
    }

    $package = Join-Path $root 'src/ddlp_pdftodxf'
    $icon = Join-Path $PSScriptRoot 'pdftodxf-toolkit.ico'
    $dist = Join-Path $root 'dist/windows'
    $work = Join-Path $root 'build/windows'
    $null = New-Item -ItemType Directory -Path $work -Force
    $launcher = Join-Path $work 'launcher.py'
    Set-Content -LiteralPath $launcher -Encoding utf8 -Value @(
        'from ddlp_pdftodxf.desktop import main',
        'raise SystemExit(main())'
    )

    # Propriétés Windows de l'exécutable : nom public, éditeur DDLP Lab et version du livrable (source : __version__).
    $numbers = @("$version".Trim().Split('.') | ForEach-Object { [int]$_ })
    while ($numbers.Count -lt 4) { $numbers += 0 }
    $tuple = $numbers[0..3] -join ', '
    $display = "$version".Trim()
    $versionFile = Join-Path $work 'version-info.txt'
    $versionText = @"
VSVersionInfo(
  ffi=FixedFileInfo(
    filevers=($tuple),
    prodvers=($tuple),
    mask=0x3f,
    flags=0x0,
    OS=0x40004,
    fileType=0x1,
    subtype=0x0,
    date=(0, 0)
  ),
  kids=[
    StringFileInfo([
      StringTable('040C04B0', [
        StringStruct('CompanyName', 'DDLP Lab'),
        StringStruct('FileDescription', 'DDLP pdf2dxf Toolkit'),
        StringStruct('FileVersion', '$display'),
        StringStruct('InternalName', '$name'),
        StringStruct('LegalCopyright', 'DDLP Lab - licence AGPL-3.0'),
        StringStruct('OriginalFilename', '$name.exe'),
        StringStruct('ProductName', 'DDLP pdf2dxf Toolkit'),
        StringStruct('ProductVersion', '$display')
      ])
    ]),
    VarFileInfo([VarStruct('Translation', [0x040C, 1200])])
  ]
)
"@
    [System.IO.File]::WriteAllText($versionFile, $versionText, (New-Object System.Text.UTF8Encoding($false)))

    $pyinstaller = @($uvRun) + @(
        'python', '-m', 'PyInstaller', '--noconfirm', '--clean', '--onedir', '--windowed',
        '--name', $name, '--icon', $icon, '--version-file', $versionFile,
        '--distpath', $dist, '--workpath', $work, '--specpath', $work,
        '--paths', (Join-Path $root 'src'),
        '--add-data', "$($package)/web_assets:ddlp_pdftodxf/web_assets",
        '--add-data', "$($package)/legal:ddlp_pdftodxf/legal",
        $launcher
    )
    if ((Invoke-Uv @pyinstaller) -ne 0) { throw 'La construction du dossier de l application Windows a échoué.' }

    $bundle = Join-Path $dist $name
    foreach ($file in @('LICENSE.txt', 'NOTICES.txt', 'CHANGELOG.txt', 'AVERTISSEMENT.txt')) {
        Copy-Item -LiteralPath (Join-Path $package "legal/$file") -Destination $bundle -Force
    }
    if ($BundleOnly) {
        Write-Output (Join-Path $bundle "$name.exe")
        return
    }

    $setupName = "$name-$version-Windows-x64-Setup"
    $iscc = @(
        "/DAppVersion=$version", "/DBundleDir=$bundle", "/O$dist", "/F$setupName",
        (Join-Path $PSScriptRoot 'setup.iss')
    )
    if ((Invoke-Iscc @iscc) -ne 0) { throw 'La creation de l installateur a échoué.' }
    Write-Output (Join-Path $dist "$setupName.exe")
} finally {
    $env:UV_PROJECT_ENVIRONMENT = $previousEnv.UV_PROJECT_ENVIRONMENT
    $env:PYINSTALLER_CONFIG_DIR = $previousEnv.PYINSTALLER_CONFIG_DIR
    $env:INNO_SETUP_DIR = $previousEnv.INNO_SETUP_DIR
    Pop-Location
}
