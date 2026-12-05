$ErrorActionPreference = 'Stop'
Set-Location $PSScriptRoot
$env:PYTHONUTF8 = '1'
function Check-Last { if ($LASTEXITCODE -ne 0) { throw "Command failed ($LASTEXITCODE)." } }
foreach ($cmd in @('node','npm.cmd','cargo','rustc','python')) { if (-not (Get-Command $cmd -ErrorAction SilentlyContinue)) { throw "Missing tool : $cmd. See README.md." } }
python -c 'import sys; assert sys.version_info[:3] == (3,15,2), "Use the reviewed CPython 3.15.2 build"'; Check-Last
Write-Host '[1/5] Preparing build tools'
python -m venv --clear .venv-build; Check-Last
New-Item -ItemType Directory -Force release-local\audit | Out-Null
& .venv-build\Scripts\python.exe -m pip install --only-binary=:all: --report release-local\audit\pip-install-report.json -r engine\requirements.txt -r engine\build-requirements.txt; Check-Last
if (-not (Test-Path package-lock.json) -or -not (Test-Path src-tauri\Cargo.lock)) { throw 'Dependency lockfiles missing.' }
npm.cmd ci --no-audit --no-fund; Check-Last
& .venv-build\Scripts\python.exe -m pip check; Check-Last
& .venv-build\Scripts\python.exe scripts\audit-dependencies.py; Check-Last
npm.cmd audit --audit-level=high; Check-Last
npm.cmd test; Check-Last
& .venv-build\Scripts\python.exe tests\image_formats.py; Check-Last
Write-Host '[2/5] Building and testing standalone engine'
& .venv-build\Scripts\python.exe scripts\stage_runtime.py; Check-Last
& .venv-build\Scripts\python.exe scripts\test_runtime.py src-tauri\runtime; Check-Last
Write-Host '[3/5] Building Tauri and NSIS installer'
npm.cmd run tauri build -- --bundles nsis; Check-Last
Write-Host '[4/5] Installer checksum'
New-Item -ItemType Directory -Force release-local | Out-Null
$version = (Get-Content package.json -Raw | ConvertFrom-Json).version
$installers = @(Get-ChildItem src-tauri\target\release\bundle\nsis -Filter "*${version}*x64*setup.exe")
if ($installers.Count -ne 1) { throw 'Expected installer not found.' }
foreach ($installer in $installers) {
  $name = "PDF-Minimal-$version-Windows-x64.exe"
  $dest = Join-Path (Resolve-Path release-local) $name
  Copy-Item $installer.FullName $dest -Force
  $hash=(Get-FileHash $dest -Algorithm SHA256).Hash.ToLowerInvariant()
  "$hash  $name" | Set-Content -Encoding ascii "$dest.sha256"
  & .venv-build\Scripts\python.exe scripts\release_evidence.py src-tauri\runtime $dest; Check-Last
}
Write-Host '[5/5] Candidate installer in release-local. Test installation on a clean Windows machine before distribution.'
