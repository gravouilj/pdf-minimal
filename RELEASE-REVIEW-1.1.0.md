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

## Completed source review run — 47555764906

Both jobs passed at commit `2a9ee2eec96cd842440f6ebccfee33898ca9bb14`. The ZIPs passed integrity and candidate-pairing checks. These are historical **unretained test bytes**, not downloadable release files.

| Platform | Installer SHA-256 | Source ZIP SHA-256 | ZIP bytes |
| --- | --- | --- | ---: |
| macOS ARM64 | `46862b7e11abd94b55e38a8bb3a0227aeea9130985430802dd1e99735ce8b1ad` | `e3b01a03750a3f592024902845ba497f3beeabdcfc5a8a24f679f9a20dc20f2b` | 235197551 |
| Windows x64 | `da9624f57a2f0d7c639840380b3b9d85a40bb6afbd710ae4ddbb1a55fe9198b4` | `3a310428ede2db17101acabd12c59c2b03457f3fac4a7ad6df8bfafc5b6e42f8` | 136712430 |

The 19 distinct Rust crate checksums from [supplemental notices](third-party-notices/README.md) match the current Cargo.lock. The same 4 native npm build packages were flagged; all Python package source records were present. The Pillow wheel hashes are unchanged from 1.0.0 (macOS `04a63720f79e22fd54d897c233a68314c50ca0603360f54ce2bd5db8f0f43782`; Windows `d4737f50d23ddd11d6685faacbb9252887dde0bc7997127757247983d74399d6`). The 1.1.0 assembler now also requests the official CPython 3.15.2 source tarball and all 19 flagged crate archives, checks pinned hashes and includes the notice supplement. The separate source-only validation tests downloads without rebuilding installers. Source-only verification [47557656334](https://github.com/gravouilj/pdf-minimal/actions/runs/47557656334) passed: all 20 pinned source archives were downloaded and their hashes verified.

### Remaining decision on Windows

The actual 1.1.0 worker again includes VCRUNTIME140.dll, VCRUNTIME140_1.dll, ucrtbase.dll and API-set DLLs. [CPython's exact Windows terms](https://github.com/python/cpython/blob/v3.15.2/PC/crtlicense.txt) extend to Microsoft Distributable Code embedded in linked executable/library files, not merely separately bundled DLLs. [Microsoft redistribution guidance](https://learn.microsoft.com/en-us/cpp/windows/redistributing-visual-cpp-files) requires the applicable license and terms. Removing a few DLL files or attaching a generic AGPL notice does not establish compliance. Identify the applicable grant and review any end-user/distributor acceptance mechanism with qualified advice before the Windows release. WebView2 uses the official online bootstrapper deployment approach; missing-runtime testing and applicable terms still need review.

Both platforms still require review of actual native CPython/Pillow dependencies and Homebrew LGPL replacement/relinking where applicable. No further identical test rebuilds are needed merely to review the recorded evidence. Use an appropriately controlled local/private build environment to retain the final candidate and associated archives, then validate those exact bytes before deciding to publish. Do not assume a public Actions artifact is private.

## Retaining review candidates

The existing native installer validation workflow now retains exactly two installers and two source ZIPs in a distinct unpublished v1.1.0 draft after source integrity checks. It creates a draft only for the exact official main commit, refuses an existing public release/tag or a draft at another revision, never clobbers, renames or deletes assets, and checks all four GitHub-reported digests against the build outputs. No public Actions binary artifacts. **Do not publish while the workflow runs or before the remaining review gates are met.** A retry that produces different bytes refuses to overwrite the earlier asset; preserve it for review. The workflow does not modify v1.0.0.
