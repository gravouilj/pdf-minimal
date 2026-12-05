# Release readiness checklist

Complete the applicable checks for each platform before distributing binaries.

## Build and security

- [x] Verify the exact clean build commit, installer hash, architecture and runtime manifest (retained builds; see SOURCES-1.0.0.md).
- [ ] Review current security advisories for Ghostscript, Python, native libraries, npm, Rust and platform components. Review the approved Ghostscript version before changing its build pin.
- [x] Inspect dependency locks, exact Python package versions and hashes, and frozen worker native inventory (separate license and native advisory review remains open).
- [ ] Run regression tests, then install from a real download on a clean target machine and exercise the four PDF tools offline.
- [ ] Validate file protection, resource use, language selection, page previews, payment links and update preferences.

Ghostscript runs with SAFER and in a separate process with a cleaned environment and temporary working directory. Image and preview safeguards reduce some resource risks, but are not an OS sandbox. Complex PDFs can still consume resources; merged documents can retain annotations/actions. PDF Minimal is not a PDF sanitization or secure redaction tool.

## Distribution

- [ ] Collect exact corresponding sources, modifications, recipes and build scripts as required, complete license notices, and review redistribution conditions for the actual bundled components.
- [ ] Verify platform trust requirements and document limitations without advising global security bypasses.
- [ ] Review public release notes, privacy statements, download links and checksums; do not attach private build receipts or local reports.
- [ ] Confirm the public release contains only tested platform installers and matching source/notice assets.
- [ ] After publication, validate the real update notification and direct download path from an older compatible version.

Mac Apple Silicon may be released independently after its requirements are met. Windows x64 and Intel Mac must be validated separately. See [distribution](DISTRIBUTION.md) and [release process](RELEASE-PROCESS.md).

## Retained 1.0.0 candidates — 2026-12-05

All four jobs in [47545626211](https://github.com/gravouilj/pdf-minimal/actions/runs/47545626211) passed: build provenance, source/archive integrity, independent Windows installation and GUI/worker smoke tests, independent macOS mounted DMG and startup/worker smoke tests. Both builds use CPython 3.15.2 and Pillow 13.0.0; exact SHA-256 values are in SOURCES-1.0.0.md. This confirms hosted-runner validation, not full physical-machine or interactive UI coverage. No rebuild is needed to update the notes.

Current upstream review: [Ghostscript CVE table](https://ghostscript.com/releases/cve/) lists fixes in 10.08.0, including CVE-2026-125396. [CPython 3.15.2](https://www.python.org/downloads/release/python-3152/) is a security release. [Pillow 13.0.0 documentation](https://pillow.readthedocs.io/en/stable/releasenotes/13.0.0.html) states that FriBiDi itself is not shipped in its wheels; [build documentation](https://pillow.readthedocs.io/en/stable/installation/building-from-source.html) states official binaries do not enable libimagequant. SBOM listing alone is not proof of inclusion. [Microsoft's WebView2 distribution guidance](https://learn.microsoft.com/en-us/microsoft-edge/webview2/concepts/distribution) supports downloading the bootstrapper at setup. These findings do not establish comprehensive native security/license clearance.

**Specific unresolved Windows redistribution condition:** the actual worker inventory lists VCRUNTIME140.dll, VCRUNTIME140_1.dll and Universal CRT components. [CPython v3.15.2 PC/crtlicense.txt](https://github.com/python/cpython/blob/v3.15.2/PC/crtlicense.txt) requires distributors and end users to agree to terms protecting Microsoft Distributable Code. [Microsoft's redistribution guidance](https://learn.microsoft.com/en-us/cpp/windows/redistributing-visual-cpp-files) limits redistribution to appropriately licensed users subject to its terms. The current NSIS configuration has no configured license acceptance page; the applicable grant and adequate acceptance mechanism have not been established. Do not represent AGPL as the license of these Microsoft components. Confirm redistribution rights and the acceptance mechanism (or remove redistributable components where technically and legally appropriate) before Windows binary publication. Confirm remaining native source/notice and LGPL conditions for both platforms. Keep the existing technically validated files in the unpublished draft; no automatic publication.
