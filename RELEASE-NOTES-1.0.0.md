# PDF Minimal 1.0.0

> **UNPUBLISHED — historical candidate data below.** Old Pillow 12.3.0 installers are superseded. Replace checksums and source revisions with the newly tested Pillow 13.0.0 / CPython 3.15.2 candidates before publishing.

Free, open-source, unlimited PDF tools for macOS Apple Silicon and Windows x64.

- Compress, merge, convert and remove PDF pages locally.
- Eleven language variants, optional update checks and voluntary support.
- JPG, PNG, WebP, TIFF and BMP input; HEIC/HEIF input on supported macOS systems.
- No document upload, account, subscription or usage limit.

## Installation

The macOS DMG is ad-hoc signed, not Apple-notarized. Windows setup is not commercially signed and may require an internet connection to install Microsoft WebView2 if missing. Verify the SHA-256 of your download and follow the operating system's documented security procedures for trusted individual applications. Do not disable system security protections. Intel Mac and Windows ARM64 are not offered in this release.

If Gatekeeper blocks the Mac app on first launch, see the [illustrated macOS first-launch guide](https://github.com/gravouilj/pdf-minimal#macos-first-launch) and [Apple's security guidance](https://support.apple.com/en-us/102445). Only approve an individual app if you trust the download, have verified its integrity and accept the risks. The DMG and EXE are the installers; the source ZIPs and checksum files are supporting materials.

## Installer checksums and source revisions

| Platform | SHA-256 |
| --- | --- |
| macOS ARM64 | `48e9567587f5331f3dca71927cb8929f2bb0689b6609ed53bfa2ba0c06221791` |
| Windows x64 | `b85d88a2ae1f60667f4a4fcc11de1ab25462366e69a152986a3a681aa8b9d9fb` |

Exact application source: [macOS](https://github.com/gravouilj/pdf-minimal/tree/68c4d9de0380f0bfc3597b81b15ebfefc6a03cdb) and [Windows](https://github.com/gravouilj/pdf-minimal/tree/077765e8c6dc3b814f5b65558d0c136b2b9feaf2). See [platform source map](https://github.com/gravouilj/pdf-minimal/blob/main/SOURCES-1.0.0.md) for all four uploaded file hashes. These are candidate records, pending release approval.

## Sources and licenses

This software is based in part on the work of the Independent JPEG Group and the FreeType Team.

The platform-specific source archives contain the exact application source revision recorded for each installer, build inputs, notices and source references. Consult SOURCE-INDEX.json inside each archive and [the distribution documentation](https://github.com/gravouilj/pdf-minimal/blob/main/DISTRIBUTION.md). PDF Minimal is AGPL-3.0-only; third-party terms apply separately. See also the [supplemental third-party notices](https://github.com/gravouilj/pdf-minimal/tree/main/third-party-notices).

**Draft status:** publication is pending final review of corresponding sources, licensing and independent installation tests. Do not publish until these conditions have been met. The draft must remain unpublished during the Windows upload.
