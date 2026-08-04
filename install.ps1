$ErrorActionPreference = "Stop"
$SourceDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$HermesHome = if ($env:HERMES_HOME) { $env:HERMES_HOME } else { Join-Path $HOME ".hermes" }
$Target = Join-Path $HermesHome "skills\telegram-sticker-publisher"
if ((Resolve-Path $SourceDir).Path -eq $Target) {
    Write-Host "Skill is already installed at $Target"
    exit 0
}
New-Item -ItemType Directory -Force -Path (Split-Path -Parent $Target) | Out-Null
if (Test-Path $Target) { Remove-Item -Recurse -Force $Target }
Copy-Item -Recurse -Force $SourceDir $Target
Write-Host "Installed: $Target"
Write-Host "Invoke with: /telegram-sticker-publisher"
