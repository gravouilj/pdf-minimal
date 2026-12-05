# PDF Minimal 1.0.0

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
| macOS ARM64 | `de2d5e87bbe38c25e579d457e140d3c42ef489373069d68e3e8bad9a7d4645ac` |
| Windows x64 | `5000e037098e26c0b34a53aef426a07cc87a8cec8d7adc0e70dc31dbf9baf054` |

Exact application source: [macOS](https://github.com/gravouilj/pdf-minimal/tree/090f08378b63c1d686628c899b7b5c24adc960bc) and [Windows](https://github.com/gravouilj/pdf-minimal/tree/c9af140e7020481c9241e70de930d157041b207c). See [platform source map](https://github.com/gravouilj/pdf-minimal/blob/main/SOURCES-1.0.0.md) for all four uploaded file hashes. Both retained installers passed independent hosted-runner installation, startup and PDF engine tests. The builds use Pillow 13.0.0, CPython 3.15.2 and Ghostscript 10.08.0. See the [validation run](https://github.com/gravouilj/pdf-minimal/actions/runs/47545626211).

## Sources and licenses

This software is based in part on the work of the Independent JPEG Group and the FreeType Team.

The platform-specific source archives contain the exact application source revision recorded for each installer, build inputs, notices and source references. Consult SOURCE-INDEX.json inside each archive and [the distribution documentation](https://github.com/gravouilj/pdf-minimal/blob/main/DISTRIBUTION.md). PDF Minimal is AGPL-3.0-only; third-party terms apply separately. See also the [supplemental third-party notices](https://github.com/gravouilj/pdf-minimal/tree/main/third-party-notices).

**Draft status:** technical validation is complete on hosted runners. Corresponding-source and redistribution conditions still require review; exclude all superseded installers and internal review assets before publication.
