<p align="center"><img src="src/icon.png" width="96" alt="PDF Minimal logo"></p>

# PDF Minimal — Free offline PDF compressor & tools for macOS and Windows

**Your PDFs. Your computer. No cloud required.**

Compress, merge, convert and remove PDF pages locally. Free, open source and unlimited, with no document uploads, account, subscription or ads. PDF Minimal is a lightweight desktop application by [Enjevenir](https://enjevenir.vercel.app/), available in 11 language variants.

## Download PDF Minimal

<!-- DOWNLOADS:BEGIN -->
**Free download — choose your platform**

[![Download macOS Apple Silicon (v1.2.0)](docs/downloads/macOS-arm64.svg)](https://github.com/gravouilj/pdf-minimal/releases/download/v1.2.0/PDF-Minimal-1.2.0-macOS-arm64.dmg)  [![Download Windows x64 (v1.2.0)](docs/downloads/Windows-x64.svg)](https://github.com/gravouilj/pdf-minimal/releases/download/v1.2.0/PDF-Minimal-1.2.0-Windows-x64.exe)

Only use the installers linked here; never download assets whose names begin with `superseded-`.

### Latest available download by platform

| Platform | Version | Installer |
| --- | --- | --- |
| macOS Apple Silicon | v1.2.0 | [Download DMG](https://github.com/gravouilj/pdf-minimal/releases/download/v1.2.0/PDF-Minimal-1.2.0-macOS-arm64.dmg) |
| macOS Intel | Not released | — |
| Windows x64 | v1.2.0 | [Download EXE](https://github.com/gravouilj/pdf-minimal/releases/download/v1.2.0/PDF-Minimal-1.2.0-Windows-x64.exe) |

### Release history — newest version first

| Version | macOS Apple Silicon | macOS Intel | Windows x64 |
| --- | --- | --- | --- |
| [v1.2.0](https://github.com/gravouilj/pdf-minimal/releases/tag/v1.2.0) | [DMG](https://github.com/gravouilj/pdf-minimal/releases/download/v1.2.0/PDF-Minimal-1.2.0-macOS-arm64.dmg) | — | [EXE](https://github.com/gravouilj/pdf-minimal/releases/download/v1.2.0/PDF-Minimal-1.2.0-Windows-x64.exe) |
| [v1.1.0](https://github.com/gravouilj/pdf-minimal/releases/tag/v1.1.0) | [DMG](https://github.com/gravouilj/pdf-minimal/releases/download/v1.1.0/PDF-Minimal-1.1.0-macOS-arm64.dmg) | — | [EXE](https://github.com/gravouilj/pdf-minimal/releases/download/v1.1.0/PDF-Minimal-1.1.0-Windows-x64.exe) |
| [v1.0.0](https://github.com/gravouilj/pdf-minimal/releases/tag/v1.0.0) | [DMG](https://github.com/gravouilj/pdf-minimal/releases/download/v1.0.0/PDF-Minimal-1.0.0-macOS-arm64.dmg) | — | [EXE](https://github.com/gravouilj/pdf-minimal/releases/download/v1.0.0/PDF-Minimal-1.0.0-Windows-x64.exe) |

[All releases and release notes](https://github.com/gravouilj/pdf-minimal/releases)

Only uploaded installers in stable releases are listed. Older versions are provided for reference; prefer the newest compatible release. Check release notes for checksums, sources and platform requirements.
<!-- DOWNLOADS:END -->

Official publisher: [Enjevenir](https://enjevenir.vercel.app/). GitHub Releases is the official download channel. Use the direct installer links above; the release pages provide checksums, sources and installation information.

## Installation

Choose the installer for your platform, not the source archive:

- **macOS (Apple Silicon):** download the `.dmg`, open it and drag PDF Minimal into Applications.
- **Windows (x64):** download and run the `.exe`. Setup may need internet access to obtain Microsoft WebView2 if it is missing; PDF processing works offline afterwards.

The `-sources.zip` archives contain source code and third-party materials for transparency and license obligations. The `.sha256` files, when provided, are integrity checksums, not installers. Compare your download's SHA-256 with the digest shown for the official GitHub release asset. A matching checksum checks file integrity; it does not replace code signing or prove an application is safe.

### macOS first launch

PDF Minimal 1.2.0 is ad-hoc signed, without an Apple Developer ID signature or Apple notarization. macOS Gatekeeper may therefore show an alert that Apple cannot check PDF Minimal for malicious software. This is a genuine security warning, not proof that malware was detected or that the app is safe.

Only if you trust the official Enjevenir download, have verified its integrity, and choose to accept the risk of running non-notarized software:

1. Try to launch PDF Minimal from Applications. If the verification alert blocks it, choose **Done**.
2. Open **System Settings → Privacy & Security** and scroll down to **Security**.
3. Next to the message about PDF Minimal, choose **Open Anyway**.
4. Confirm the exception for this app and authenticate if macOS asks.

<img src="docs/screenshots/macos-open-anyway.webp" alt="Actual macOS Privacy and Security settings in French, showing PDF Minimal blocked and the Open Anyway (Ouvrir quand même) button" width="568">

*Actual screenshot from the macOS 1.0.0 installation test (French system language). The button may be available for only about an hour after the first launch attempt.*

Subsequent launches of the same approved app should work normally. Keep Gatekeeper enabled. Do not override warnings that explicitly report malware, a damaged app or a revoked authorization. Managed Macs may restrict this exception.

See Apple's official guide: [Safely open apps on your Mac](https://support.apple.com/en-us/102445).

## Why keep your PDFs offline?

Online tools such as iLovePDF Web are convenient, but their server-side tools require sending your documents to a third party. [iLovePDF's security policy](https://www.ilovepdf.com/help/security) states that standard uploaded files are normally deleted within two hours; its desktop app also supports local processing.

**Why upload a confidential document at all when you can process it on your own computer?** PDF Minimal performs its PDF operations locally and is free and open source, with no usage limits. You do not need to rely on a remote service's file-retention policy for these operations.

## What can PDF Minimal do?

- **Compress PDF files offline:** individual and batch compression, target file size, folder selection, custom DPI and grayscale, and contextual guidance if a file does not shrink.
- **Optimize image-heavy PDFs:** optional JPEG recompression with three settings, a per-page extractable-text check before saving in JPEG mode, and first-page before/after comparison after successful individual compression. Text extraction comparison does not guarantee OCR quality or readability.
- **Merge PDFs:** combine documents and change their order.
- **Convert images to PDF:** JPG, PNG, WebP, TIFF, BMP; HEIC/HEIF via the macOS system decoder. HEIC/HEIF is not supported on Windows.
- **Convert PDF to JPEG:** export pages as images locally.
- **Remove PDF pages:** select pages using thumbnails; optional compression for PDF outputs.

## Languages

French · English · Spanish · German · Italian · Portuguese · Japanese · Simplified Chinese · Traditional Chinese · Arabic · Hindi. The app follows the preferred system language by default (English fallback), with a manual language selector and local preference storage. Translations are included in the installer, with no translation service or network request. Native file dialogs follow the operating system language. See [localization and translation tests](LOCALIZATION.md).

## Update notifications

Optional weekly update checks and a manual check use public GitHub release metadata only. The newest compatible stable release is selected separately for each platform and processor architecture. Disabled by default; no automatic download or installation. GitHub sees ordinary connection metadata (including IP address). See [update policy](UPDATES.md).

## Frequently asked questions

**Can I compress PDFs offline for free?** Yes. PDF Minimal processes documents on your computer without a subscription or usage limit. Internet is not required for PDF operations.

**Can I merge PDF files or convert JPG to PDF without uploading them?** Yes. Merge, image conversion, PDF to JPEG and page removal are all local operations.

**Is PDF Minimal an offline alternative to iLovePDF?** Yes, for the four supported tool groups: PDF compression, merging, image/PDF conversion and page removal. It is not intended to reproduce every iLovePDF feature.

**Is PDF Minimal available for Windows and Mac?** The current release targets macOS Apple Silicon and Windows x64. Intel Mac is not yet validated. The download section above lists only published installers; see the release notes for installation requirements.

**How do I update PDF Minimal?** Use the Updates dialog or macOS application menu. Optional weekly checks are off by default. Download the matching installer and install it manually.

## Privacy by design

PDF processing happens locally on your computer. No PDF upload, account, advertising, or application telemetry. The app is designed to preserve original files. The optional publisher/support links open the default browser only when clicked. External sites process normal connection and payment information separately. If you save to a synced folder, your operating system may sync it independently. Signed, encrypted and interactive PDFs have limitations; temporary files may remain after a crash.

## Support PDF Minimal

PDF Minimal is free and unlimited. If it helps you, you can make a voluntary one-time contribution to support development. No feature or license is unlocked by payment.

[2 €](https://buy.stripe.com/bJe9AVgNxakoc1PckTcZa06) · [5 €](https://buy.stripe.com/dRmdRbdBl78c9TH70zcZa05) · [10 €](https://buy.stripe.com/eVq6oJap93W0fe1ckTcZa04) · [15 €](https://buy.stripe.com/7sY8wRgNxcsw3vj98HcZa03) · [30 €](https://buy.stripe.com/00w4gBbtd504d5TgB9cZa02) · [50 €](https://buy.stripe.com/14A4gB68T0JOd5Tet1cZa01) · [Choose your amount](https://buy.stripe.com/cNi8wRdBlfEIaXL5WvcZa07)

Payments take place on Stripe in your browser. No document information is passed to Stripe by the application. 

## Technology and third-party components

| Component | Purpose | Main upstream license |
| --- | --- | --- |
| [Tauri 2](https://tauri.app/) / [Rust](https://www.rust-lang.org/) | Desktop shell and native code | MIT / Apache-2.0 |
| HTML, CSS, JavaScript / [Vite](https://vite.dev/) | UI and build tooling | App: AGPL-3.0-only; Vite: MIT |
| [Ghostscript](https://www.ghostscript.com/) | PDF compression and JPEG rendering | AGPL-3.0 (open-source distribution) |
| [pypdf](https://github.com/py-pdf/pypdf) | Merge and remove pages | BSD-3-Clause |
| [Pillow](https://github.com/python-pillow/Pillow) | Image conversion | MIT-CMU |
| macOS ImageIO via system `sips` | HEIC/HEIF input on macOS | Operating system component; not redistributed |
| [Python](https://www.python.org/) | PDF worker runtime | PSF and other included notices |
| [PyInstaller](https://pyinstaller.org/) | Standalone worker packaging | GPL-2.0 with exception; some Apache-2.0 files |

This software is based in part on the work of the Independent JPEG Group and the FreeType Team. Portions use the [FreeType Project](https://freetype.org/).

The table is an overview, not a complete license manifest. Native codecs, bundled libraries, fonts, platform components and build dependencies require separate review. See [distribution requirements](DISTRIBUTION.md), [release readiness audit](RELEASE-AUDIT.md) and the [1.0.0 candidate source map](SOURCES-1.0.0.md).

## Installation and source code

The project aims to provide standalone installers; no development tools are needed by end users after installation. Windows setup may download Microsoft WebView2 if it is missing; PDF operations remain offline after installation. The current 1.2.0 installers are not Apple-notarized or commercially signed. Follow the platform's security instructions only for a trusted download. See [build instructions](DEVELOPMENT.md), [distribution requirements](DISTRIBUTION.md) and [release process](RELEASE-PROCESS.md).

## License

[GNU AGPL v3](LICENSE). Third-party software, including Ghostscript, has its own licensing notices and corresponding source obligations. See the release notes and accompanying source/notice archives for platform-specific distribution information.
