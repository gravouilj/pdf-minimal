# PDF Minimal 1.1.0 — release preparation (not published)

## Technical validation

- All five new compression features and existing PDF operations passed the native preflight [47552411294](https://github.com/gravouilj/pdf-minimal/actions/runs/47552411294).
- Final-version security preflight [47553599807](https://github.com/gravouilj/pdf-minimal/actions/runs/47553599807) passed on both platforms.
- [Installer validation 47553599893](https://github.com/gravouilj/pdf-minimal/actions/runs/47553599893) passed on macOS ARM64 and Windows x64, at commit `39de3711555cde7f41d5c66be2a1e485395bf73c`. Installed runtime hashes matched the build, relocated worker tests passed, and desktop startup succeeded. These are automated hosted-runner tests, not interactive end-user validation.

| Test installer | SHA-256 |
| --- | --- |
| macOS ARM64 | `dbe54b286ce7a2b05fbce6087fcac02ef14ea909822f7d751ee38e6487cb8be1` |
| Windows x64 | `b325925c38a7db9fa3838b83e49cbf234094d8350ef0bb0deb83a6905a752842` |

These exact test binaries were not retained or uploaded. Do not reuse these hashes for a subsequent build.

## Distribution gates

- Assemble exact candidate-specific source archives with the existing source collectors. Verify hashes and matching build revision; do not reuse the 1.0.0 archives for 1.1.0.
- Review actual CPython native components, Microsoft Distributable Code conditions and WebView2 terms on Windows, Pillow wheel native sources and notices, Ghostscript/Homebrew dependencies and fonts, and any LGPL relinking obligations. Existing notices and source links are evidence, not clearance.
- Keep the 1.0.0 public assets, tag and release untouched by the 1.1.0 test workflow. No public binary or unreviewed archive uploads.
- Verify the exact retained final candidate, interactive use and offline operation before release. Commercial code signing and Apple notarization are not established.
- Publish with platform-specific source archives, checksums and truthful installation notes only after review. Update the download catalogue from the actual public release.

See [DISTRIBUTION.md](DISTRIBUTION.md) and [RELEASE-AUDIT.md](RELEASE-AUDIT.md). No new features or dependency changes are part of this phase.
