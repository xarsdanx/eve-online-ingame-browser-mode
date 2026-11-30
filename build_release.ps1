$ErrorActionPreference = 'Stop'

# Refresh the ready-to-install evejs-igb folder from the canonical src/ tree.
# Prebuilt binaries are left untouched.
$root = Split-Path -Parent $MyInvocation.MyCommand.Path
$src = Join-Path $root 'src'
$dest = Join-Path $root 'evejs-igb'

if (-not (Test-Path -LiteralPath $src)) { throw "Missing source folder: $src" }
if (-not (Test-Path -LiteralPath $dest)) { New-Item -ItemType Directory -Path $dest | Out-Null }

foreach ($name in @('browser.py', 'home.html', 'Start-Igb.bat')) {
    $from = Join-Path $src $name
    if (-not (Test-Path -LiteralPath $from)) { throw "Missing source file: $from" }
    Copy-Item -LiteralPath $from -Destination (Join-Path $dest $name) -Force
}

$iconFrom = Join-Path $src 'res\ui\texture\WindowIcons\evejsBrowser.png'
$iconDir = Join-Path $dest 'res\ui\texture\WindowIcons'
if (Test-Path -LiteralPath $iconFrom) {
    New-Item -ItemType Directory -Path $iconDir -Force | Out-Null
    Copy-Item -LiteralPath $iconFrom -Destination (Join-Path $iconDir 'evejsBrowser.png') -Force
}

Get-ChildItem -LiteralPath $dest -File | Sort-Object Name |
    Select-Object Name,Length | Format-Table -AutoSize | Out-String -Width 200
