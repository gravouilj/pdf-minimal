# Distribution and licensing

PDF Minimal is licensed under AGPL-3.0-only. Source availability does not establish that a locally built installer is ready for public distribution.

## Third-party software

Ghostscript is distributed under its AGPL terms in this project. See [Artifex licensing](https://artifex.com/licensing) and [GNU AGPL v3](https://www.gnu.org/licenses/agpl-3.0.html). Supply the corresponding source for covered binaries, including applicable modifications, build scripts and dependencies, with complete notices and durable access for recipients. Review each component's actual license: Python, pypdf, Pillow, image codecs, PyInstaller and its bootloader exception, Tauri, native libraries, fonts and WebView2. Check any LGPL relinking obligations and redistribution restrictions. An upstream link or the project's source ZIP alone is not proof of compliance. For HEIF/HEVC codecs, review the exact binary wheel's bundled notices, license-version compatibility and replacement/relinking requirements; copyright licenses do not necessarily grant patent rights. Prefer decoder-only builds when encoding is not required, subject to functional and redistribution validation.

Build manifests, receipts, hashes and collected notices are evidence for review, not a complete compliance package. Do not distribute raw local receipts or unreviewed inventories. Voluntary payment does not restrict license rights.

## Installation and trust

Preview macOS builds are ad-hoc signed and not notarized; Windows builds are not commercially signed. Platform security may block them. Use the platform's documented individual approval process only after verifying the source and integrity of a trusted download. Never disable Gatekeeper or SmartScreen globally. Managed devices may prohibit installation. The Windows 1.0.0 candidate uses Tauri's downloadBootstrapper mode: it obtains Microsoft WebView2 from Microsoft if missing, rather than bundling its full offline installer. Setup may require internet access; document this separately from offline PDF processing. Review the applicable Microsoft terms and test the missing-runtime case.

## Release requirements

Before publishing a platform installer, verify its exact build provenance, corresponding sources, notices, dependency security, SHA-256 and operation on a clean target machine. Test an actual download, offline operation, all tools, HEIC input on supported platforms and representative PDFs. SHA-256 verifies integrity but does not replace a trusted signature. Do not claim compatibility for untested architectures or OS versions.

See [release process](RELEASE-PROCESS.md) and [release readiness checklist](RELEASE-AUDIT.md).

Current candidates replace the bundled HEIC wheel with the macOS system decoder. No pillow-heif, libheif, libde265 or x265 is intended to be distributed in the Python worker. Review the actual binary inventory and remaining components before publication. Windows HEIC/HEIF support is pending native implementation.
