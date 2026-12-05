# Development

PDF Minimal uses Tauri 2 and Rust for the desktop shell, a Vite/JavaScript interface, and a local Python worker packaged with PyInstaller. Ghostscript provides PDF compression and rendering; pypdf and Pillow handle document and image operations.

## Build from source

Builds require internet access and development tools. Installed applications are intended to work offline without separately installed Python or Ghostscript. The repository contains source code, not installers.

### macOS (native Apple Silicon or Intel)

Install Xcode command line tools, Homebrew, Node.js, Python 3, Rust stable (at least 1.94), and the reviewed Ghostscript version (currently 10.08.0). Run from the repository root:

```sh
npm test
bash build.sh
```

The build uses a dedicated clean `.venv-build` environment, with direct Python runtime dependencies pinned. The build stages and relocates native libraries, packages the worker, tests the relocated runtime, builds Tauri, verifies the locally signed app, tests the packaged runtime and creates a DMG and SHA-256 file in `release-local/`. The installer targets the build machine's architecture. The macOS deployment target is 13.0; actual minimum compatibility requires testing the bundled dependencies. The macOS application is ad-hoc signed, not notarized. Do not disable system security protections.

### Windows x64

Install Microsoft C++ Build Tools, Rust stable MSVC (at least 1.94), Node.js, Python 3 and the official Ghostscript AGPL x64 10.08.0 distribution. Run in PowerShell:

```powershell
.\build-windows.ps1
```

Set `PDFMINIMAL_GS_SOURCE` to the Ghostscript installation directory or executable if detection fails. An internet connection may be needed during setup if WebView2 is not already present; no network access is required for PDF operations. The script creates an NSIS installer with on-demand WebView2 bootstrapper installation and a SHA-256 file. A manually triggered GitHub Actions workflow builds and smoke-tests a Windows x64 candidate. CI also installs into a fresh directory, checks installed runtime hashes and reruns the engine tests. The audit metadata is archived separately. Installer retention is disabled by default. For the 1.0.0 delivery workflow, explicitly enabling upload_candidate attaches the tested Windows installer and source assets to the existing unpublished v1.0.0 draft only. It never publishes the release; see [release process](RELEASE-PROCESS.md).

HEIC/HEIF input uses the macOS system `sips` decoder. The Windows candidate does not support HEIC/HEIF; Windows native WIC support requires separate implementation and testing. The build does not distribute pillow-heif or its HEVC libraries.

## Testing

- `npm test`: localization, version selection, download catalog and release preparation checks.
- `python tests/smoke.py`: synthetic PDF engine regression tests (requires engine dependencies and Ghostscript).
- `scripts/test_runtime.py`: relocated runtime tests, including no fallback to installed Ghostscript.
- Test the downloaded installer on a clean target machine, offline, using synthetic or non-confidential files. Check all four tools, all compression levels, page thumbnails, drag and drop, optional compression, success dialogs, language persistence and update settings. Test the payment link without completing a payment.

Do not commit generated files, test documents, local configuration, logs or credentials. The frozen worker extracts temporary files during operations; relocation tests are not a complete OS sandbox or clean-machine test.

## Contributing

Use a focused branch and a pull request. Keep changes small, document behavior changes, and include regression tests. Use English for project documentation, code comments and issue reports; localized interface strings remain in their intended languages. Do not include personal documents or identifying logs in reports.

See [localization](LOCALIZATION.md), [updates](UPDATES.md), [security](SECURITY.md), and [distribution](DISTRIBUTION.md).
