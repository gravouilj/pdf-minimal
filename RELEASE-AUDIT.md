# Release readiness checklist

Complete the applicable checks for each platform before distributing binaries.

## Build and security

- [ ] Verify the exact clean build commit, installer hash, architecture and runtime manifest.
- [ ] Review current security advisories for Ghostscript, Python, native libraries, npm, Rust and platform components. Review the approved Ghostscript version before changing its build pin.
- [ ] Review dependency locks, exact Python package versions and hashes, and the frozen worker's native contents.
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
