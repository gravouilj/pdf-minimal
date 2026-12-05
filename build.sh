#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
[[ "$(uname -s)" == Darwin ]] || { echo 'On Windows, use build-windows.ps1.'; exit 1; }
export PATH="$HOME/.cargo/bin:/opt/homebrew/bin:/usr/local/bin:$PATH"
PYTHON3="${PDFMINIMAL_PYTHON:-python3}"
for cmd in node npm cargo rustc "$PYTHON3" brew gs; do
  command -v "$cmd" >/dev/null || { echo "Missing build tool : $cmd. See README.md."; exit 1; }
done
"$PYTHON3" - "$(cargo --version)" <<'PY'
import re,sys
m=re.search(r'cargo (\d+)\.(\d+)',sys.argv[1]); assert m and tuple(map(int,m.groups())) >= (1,94), 'Update Cargo: rustup update stable'
PY
"$PYTHON3" -c 'import sys; assert sys.version_info[:3] == (3,15,2), "Use the reviewed CPython 3.15.2 build"'
echo '[1/6] Installing local build tools…'
"$PYTHON3" -m venv --clear .venv-build
mkdir -p release-local/audit
.venv-build/bin/python -m pip install --only-binary=:all: --report release-local/audit/pip-install-report.json -r engine/requirements.txt -r engine/build-requirements.txt
[[ -f package-lock.json && -f src-tauri/Cargo.lock ]] || { echo 'Dependency lockfiles missing.'; exit 1; }
npm ci --no-audit --no-fund
.venv-build/bin/python -m pip check
.venv-build/bin/python scripts/audit-dependencies.py
npm audit --audit-level=high
npm test
.venv-build/bin/python tests/image_formats.py
echo '[2/6] Building standalone engine (Python and Ghostscript)…'
.venv-build/bin/python scripts/stage_runtime.py
echo '[3/6] Testing relocated engine…'
.venv-build/bin/python scripts/test_runtime.py src-tauri/runtime
echo '[4/6] Building Tauri in release mode…'
npm run tauri build -- --bundles app
APP="$PWD/src-tauri/target/release/bundle/macos/PDF Minimal.app"
[[ -d "$APP" ]] || { echo 'Application bundle not found.'; exit 1; }
R="$APP/Contents/Resources/runtime"
[[ -f "$R/pdf-worker" && -f "$R/ghostscript/bin/gs" ]] || { echo 'Bundled runtime resources not found.'; exit 1; }
chmod +x "$R/pdf-worker" "$R/ghostscript/bin/gs"
# Ad-hoc code signing is not Apple notarization.
/usr/bin/codesign --force --sign - "$R/pdf-worker"
for file in "$R/ghostscript/bin/"*; do /usr/bin/codesign --force --sign - "$file"; done
/usr/bin/codesign --force --sign - "$APP"
/usr/bin/codesign --verify --deep --strict "$APP"
echo '[5/6] Testing bundled runtime and creating DMG…'
.venv-build/bin/python scripts/test_runtime.py "$R"
mkdir -p release-local
VERSION=$(node -p "require('./package.json').version")
DMG="$PWD/release-local/PDF-Minimal-$VERSION-macOS-$(uname -m).dmg"
STAGE=$(mktemp -d)
trap 'rm -rf "$STAGE"' EXIT
/usr/bin/ditto "$APP" "$STAGE/PDF Minimal.app"
ln -s /Applications "$STAGE/Applications"
/usr/bin/hdiutil create -quiet -ov -format UDZO -volname 'PDF Minimal' -srcfolder "$STAGE" "$DMG"
(cd "$PWD/release-local" && /usr/bin/shasum -a 256 "$(basename "$DMG")") > "$DMG.sha256"
 .venv-build/bin/python scripts/release_evidence.py "$R" "$DMG"
echo '[6/6] DMG created:'
echo "$DMG"
if [[ "${CI:-}" != true ]]; then open "$APP"; open "$PWD/release-local"; fi
