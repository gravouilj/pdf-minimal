# Changelog

## 1.0.0 — Unreleased publication candidate
- Upgrade Pillow to 13.0.0 and use CPython 3.15.2 on both release targets following security review. Restrict image decoding to the declared input format and test all supported standard formats, EXIF orientation and corrupt/mismatched inputs.
- Check exact registry dependency versions against public advisories before builds; previous Pillow 12.3.0 draft binaries are superseded and must not be published.
- Freeze the four PDF tools, eleven language variants and voluntary support model after macOS preview validation and Windows CI build/engine tests.
- Use the on-demand Microsoft WebView2 bootstrapper instead of bundling the full offline installer on Windows. Internet access may be required at setup only; PDF operations remain local.
- Final binary distribution, signing, corresponding-source and clean-machine checks remain pending.


## 0.7.2 — Unreleased candidate (local macOS testing completed; distribution review pending)
- Open page previews in a large dialog, show the available thumbnail immediately and replace it with a higher-resolution image when ready.
- Show accepted image formats dynamically and retain the original image orientation.
- Show a visible in-app notification for compatible releases; keep detailed update privacy information accessible but collapsed by default.
- Emphasize voluntary support while keeping the completion button immediately usable.

## 0.7.1 — Unreleased candidate
- Pin direct Python runtime dependencies to pypdf 7.2.0 and Pillow 12.3.0; use a clean dedicated build environment.
- Replace bundled HEIC codecs with macOS system decoding; Windows HEIC support is temporarily unavailable pending native implementation. Native HEIC quality, orientation and installation tests remain required.
- Reject known HEVC wheel components during packaging, preserve previous build evidence by version.
- Keep existing PDF tools, language catalogs, Stripe links and update behavior.

## 0.7.0 — Unreleased development candidate
- Select the newest compatible stable GitHub release independently for Mac ARM64, Mac Intel and Windows x64.
- Direct download and release-note links for the selected version; retain opt-in weekly checks and manual installation.
- Generate the README download catalog from real GitHub release assets, latest compatible links first and full stable release history in descending numerical version order.
- Synchronize application version metadata; limit accidental collection of Python license-package code in notices.
- No new PDF tools or languages. Native Apple Silicon DMG generation confirmed; clean-machine and distribution review pending.

## 0.6.3 — Private preview, not publicly released
- Four offline PDF tools, optional compression of PDF outputs, page previews and success dialog.
- Standalone Mac Apple Silicon build validated in local testing; Windows and Intel Mac not validated.
- Eleven locale variants, compact interface, native macOS update menu and voluntary Stripe support.
- Initial release evidence and security hardening.
