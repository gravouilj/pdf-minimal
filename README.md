<p align="center"><img src="src/icon.png" width="96" alt="PDF Minimal logo"></p>

# PDF Minimal — Free offline PDF compressor & tools for macOS and Windows

**Your PDFs. Your computer. No cloud required.**

Compress, merge, convert and remove PDF pages locally. Free, open source and unlimited, with no document uploads, account, subscription or ads. PDF Minimal is a lightweight desktop application by [Enjevenir](https://enjevenir.vercel.app/), available in 11 language variants.

## Download PDF Minimal

<!-- DOWNLOADS:BEGIN -->
**The first public release is being prepared.** Direct installer links will appear here as soon as the corresponding stable release assets are published. The source ZIP is not an installer.

[All releases and release notes](https://github.com/gravouilj/pdf-minimal/releases)
<!-- DOWNLOADS:END -->

Official publisher: [Enjevenir](https://enjevenir.vercel.app/). GitHub Releases is the official download channel. Use the direct installer links above when available; the release pages provide checksums, sources and installation information.

## Why keep your PDFs offline?

Online tools such as iLovePDF Web are convenient, but their server-side tools require sending your documents to a third party. [iLovePDF's security policy](https://www.ilovepdf.com/help/security) states that standard uploaded files are normally deleted within two hours; its desktop app also supports local processing.

**Why upload a confidential document at all when you can process it on your own computer?** PDF Minimal performs its PDF operations locally and is free and open source, with no usage limits. You do not need to rely on a remote service's file-retention policy for these operations.

## What can PDF Minimal do?

- **Compress PDF files offline:** three compression levels powered by Ghostscript.
- **Merge PDFs:** combine documents and change their order.
- **Convert images to PDF:** JPG, PNG, WebP, TIFF, BMP; HEIC/HEIF via the macOS system decoder. HEIC/HEIF is not supported in the Windows candidate.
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

**Is PDF Minimal available for Windows and Mac?** The initial release targets macOS Apple Silicon and Windows x64. Intel Mac is not yet validated. The download section above lists only published installers; see the release notes for installation requirements.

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

The table is an overview, not a complete license manifest. Native codecs, bundled libraries, fonts, platform components and build dependencies require separate review. See [distribution requirements](DISTRIBUTION.md), [release readiness audit](RELEASE-AUDIT.md) and the [1.0.0 candidate source map](SOURCES-1.0.0.md).

## Installation and source code

The project aims to provide standalone installers; no development tools are needed by end users after installation. Windows setup may download Microsoft WebView2 if it is missing; PDF operations remain offline after installation. The initial 1.0.0 installers are not Apple-notarized or commercially signed. Follow the platform's security instructions only for a trusted download. See [build instructions](DEVELOPMENT.md), [distribution requirements](DISTRIBUTION.md) and [release process](RELEASE-PROCESS.md).

## macOS first launch

PDF Minimal is currently distributed without Apple notarization.

Because of that, macOS may show a warning such as:

> Apple could not verify “PDF Minimal” is free of malware that may harm your Mac or compromise your privacy.

If this happens, you can still open the app:

1. Try to open **PDF Minimal** once.
2. When macOS blocks it, click **Done**.
3. Open **System Settings** → **Privacy & Security**.
4. Scroll to the **Security** section.
5. Find the message about **PDF Minimal**.
6. Click **Open Anyway**.
7. Confirm by clicking **Open**.

After this first authorization, the app should open normally.

> This warning appears because the app is not yet notarized by Apple, not because macOS detected known malware.

### Example on macOS

![macOS Gatekeeper screen showing the “Open Anyway” button for PDF Minimal](docs/screenshots/macos-open-anyway.png)

## License

[GNU AGPL v3](LICENSE). Third-party software, including Ghostscript, has its own licensing notices and corresponding source obligations. See the release notes and accompanying source/notice archives for platform-specific distribution information.
