# Рендер SVG-схем замеров в PNG через headless Chrome.
# Запуск:  powershell -ExecutionPolicy Bypass -File scripts\render_guides.ps1
$ErrorActionPreference = "Continue"
$root = Split-Path -Parent $PSScriptRoot
$svgDir = Join-Path $root "assets\img\measure_svg"
$outDir = Join-Path $root "assets\img\measure"
New-Item -ItemType Directory -Force $outDir | Out-Null

$chrome = @(
  "$env:ProgramFiles\Google\Chrome\Application\chrome.exe",
  "${env:ProgramFiles(x86)}\Google\Chrome\Application\chrome.exe",
  "${env:ProgramFiles(x86)}\Microsoft\Edge\Application\msedge.exe",
  "$env:ProgramFiles\Microsoft\Edge\Application\msedge.exe"
) | Where-Object { Test-Path $_ } | Select-Object -First 1
if (-not $chrome) { throw "Chrome/Edge не найден" }

$prof = Join-Path $env:TEMP "aerodisc_guides_prof"
$ok = 0
Get-ChildItem $svgDir -Filter *.svg | ForEach-Object {
  $svgUrl = "file:///" + ($_.FullName -replace '\\', '/')
  $png = Join-Path $outDir ($_.BaseName + ".png")
  & $chrome --headless=new --user-data-dir="$prof" --no-first-run --disable-extensions --hide-scrollbars `
    --window-size=1200,800 --force-device-scale-factor=1 --screenshot="$png" $svgUrl 2>$null | Out-Null
  if (Test-Path $png) { $ok++; Write-Output ("OK  " + $_.BaseName) } else { Write-Output ("FAIL " + $_.BaseName) }
}
Write-Output "Rendered: $ok"
