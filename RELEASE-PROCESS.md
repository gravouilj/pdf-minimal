# Release process

## 1. Prepare the locally built candidate
Fetch main and keep the original installer plus its matching inventory. The examples below use 1.0.0; substitute the actual version and target for other builds. From the repository root:
```bash
git fetch origin
git switch main
git pull --ff-only
npm test
node scripts/prepare-release.mjs release-local/PDF-Minimal-1.0.0-macOS-arm64.dmg
```
The script verifies the installer against its build inventory, confirms the exact clean build commit is an ancestor of origin/main, checks architecture, versions and notice hashes, then creates a local review folder. The project-source archive is generated from the actual build commit, not the current main checkout. Do not rebuild just to package a source archive. A new build needs its own inventory. The Windows candidate uses the same process once tested. A source-only publication is separate from binary distribution. The manually dispatched Windows workflow defaults to build and smoke tests without uploading an installer. The workflow silently installs into a fresh temporary directory on the Windows runner, checks installed runtime hashes, repeats engine tests and exports audit metadata (without the installer by default). This is not a substitute for interactive installation on a clean end-user PC or testing missing WebView2. For the 1.0.0 delivery workflow, enable installer retention only for the existing unpublished draft and complete the distribution review before publishing.

## 2. Source and license review — mandatory before distribution
The folder is not a full corresponding-source archive. Review source-review.json and saved build evidence in release-local/audit. The build records pip's install report locally and includes only public PyPI artifact URLs and hashes in the build manifest; this helps identify exact wheels but is not a complete corresponding-source list. Never upload the raw pip install report. Homebrew recipe URLs are hints, not verified matching sources. Obtain exact source archives, checksums, patches, resources, build scripts and complete notices for all components whose redistribution requires them, including Ghostscript and relevant native/Python dependencies. The inventory cannot establish the complete contents of the frozen worker; inspect its build logs and dependencies separately. Verify conditions for LGPL components, codecs, fonts and WebView2 when applicable. Do not upload raw receipts. See RELEASE-AUDIT.md and https://www.gnu.org/licenses/agpl-3.0.html.

### Collect recorded Homebrew sources (macOS)
After preparing a candidate, run:
```sh
node scripts/collect-sources.mjs release-local/prepared/PDF-Minimal-1.0.0-macOS-arm64/source-review.json
```
Append `--download` to retrieve literal HTTPS URL/SHA-256 pairs from saved formula snapshots. Each file must match its recorded hash. No Ruby code is executed; no packages are installed or uploaded. Previously verified files and matching Homebrew cached downloads are reused. Literal HTTPS mirrors and the fixed full-index patch query are supported; HTTP mirrors are never used. Non-release livecheck/head URLs are ignored. Other expressions and conditional build details require manual review. Results remain in the ignored local preparation directory. The report is incomplete by design: confirm the snapshots match the build and collect missing patches, resources, worker-native/Python sources and notices before distributing.

### Inspect the packaged Python worker (macOS)
From the repository root, using the original build environment:
```sh
.venv-build/bin/python scripts/inspect-worker.py \
  "src-tauri/target/release/bundle/macos/PDF Minimal.app/Contents/Resources/runtime/pdf-worker" \
  release-local/prepared/PDF-Minimal-1.0.0-macOS-arm64/inventory.json
```
The local inspection refuses a worker whose hash or size differs from the candidate inventory. It records archived native entries, hashes and embedded notices without executing the worker. Package license metadata and codec versions queried from the local build environment are supplementary evidence, not proof of frozen binary provenance. Review the generated worker-source-review.json locally. Never publish unreviewed reports or local build receipts.

Current macOS builds use the OS decoder for HEIC/HEIF and should not contain the pillow-heif wheel or its HEVC libraries. Verify the actual archived worker, not just the package list. Legacy private previews using bundled HEVC codecs are not approved for distribution. Review remaining native components, corresponding sources, notices and applicable redistribution conditions. Windows HEIC/HEIF is not supported in this candidate.

## 3. Draft then stable publication
Once review and clean-machine tests pass, use the fixed release tag vVERSION. Where all binaries share one build commit, tag that commit. If platform builds use different commits of the same version, use a reviewed release coordination commit containing explicit per-platform source revisions and source archives, and record each installer hash and actual build commit in the release notes. Do not imply that the tag itself produced every binary. Never reuse a released tag for changed binaries. For version 1.0.0, see [candidate source map](SOURCES-1.0.0.md). GitHub CLI supports creating a draft from an existing tag; see https://cli.github.com/manual/gh_release_create. Attach only individually reviewed assets: installer, checksum, corresponding source archives, full license notices and release notes. Do not attach the entire local preparation folder. Release from the GitHub UI after checking assets and approval. The repository must be public for unauthenticated update checks and search indexing; a draft or private release will not validate the live update path.

## 4. Synchronize downloads
After publishing or adding/removing a validated platform asset, run npm run sync-downloads, review git diff -- README.md, then submit the README update through a pull request (main is protected). Run node scripts/sync-downloads.mjs --check to verify. Never advertise a missing installer. 

## 5. End-to-end update validation
After first public release, install the previous genuine compatible version locally, enable/check updates manually, verify the offered version and exact installer URL, download in the browser, compare SHA-256, install manually and confirm version plus the four PDF tools. Repeat on Windows after its installer is validated. Do not publish a fake release. No automatic installation is performed.

## Generated build files and Windows source notices

Tauri regenerates platform-specific schemas during compilation. They are not source inputs and are ignored; the authoritative configuration remains in tauri.conf.json and capabilities. The Windows job fails if other tracked or unignored files change. The Windows job also retrieves the official same-version Ghostscript source archive with a pinned SHA-256 and copies its LICENSE and doc/COPYING to the staged runtime notices. This does not certify complete corresponding source; retain the exact archive and review the upstream build inputs and remaining third-party obligations before distribution.

### Assemble the verified macOS source review archive
After collecting sources and verifying the worker, run `.venv-build/bin/python scripts/assemble-homebrew-sources.py PDF-Minimal-1.0.0-macOS-arm64`. It verifies each recorded recipe and source hash, compares the formula list to the runtime manifest, collects inventoried notices, and includes the original Leptonica 1.87.0 upstream notice, independently checked against its Git blob hash and tied to the exact official source archive SHA-256. It deliberately produces a local **review** archive, not a publication-ready compliance package. Review all source/notice contents and remaining components before distributing. No raw receipts or installers are included.

The additional Leptonica notice is preserved verbatim from https://github.com/DanBloomberg/leptonica/blob/1.87.0/leptonica-license.txt (Git blob `73d44c601c0746534128804c3fb0b93772897f82`). The script stops if the source archive changes. The notice is supplied as accompanying documentation, not a change to the already-built installer.

## Retain the 1.0.0 draft assets

After preparing and assembling the verified Mac Homebrew archive, run `.venv-build/bin/python scripts/assemble-draft-assets.py PDF-Minimal-1.0.0-macOS-arm64`. The script is intentionally specific to the reviewed 1.0.0 candidate, checks the existing Mac archive digest, records exact PyPI source distributions and registry source references for resolved Cargo/npm packages, and copies their available license files. It does not publish or certify compliance. Create an unpublished v1.0.0 release with RELEASE-NOTES-1.0.0.md. Upload the Mac assets from release-local/draft/PDF-Minimal-1.0.0-macOS-arm64. Dispatch windows-candidate.yml on main with upload_candidate=true to retain the tested EXE and source archive in that same draft, rather than a public binary artifact. This mode requires a draft release and a write-enabled workflow token. Do not publish while the workflow runs. The installer is attached first so a source-assembly failure will not discard the tested Windows binary. Review the two source indexes and missing notice lists, resolve redistribution and clean-machine testing requirements, and remove the draft-only review assets and status paragraph only after approval. Then publish and synchronize README through a pull request.

## Security rebuild of the unpublished 1.0.0 draft

The old Pillow 12.3.0 draft is superseded; never publish it. Both build targets use CPython 3.15.2 and Pillow 13.0.0. Wait for Release security preflight on both native runners and review actual advisories and Pillow SBOM before building. It also freezes the worker with the same PyInstaller flags, checks for unexpected bundled HEVC libraries and runs the image tests on that frozen executable. It creates no installer or release asset. The local and Windows build scripts repeat package checks, npm audit, OSV and image regression tests before packaging. The OSV check includes build-only and other-platform packages; investigate matches, do not bypass without documented assessment. Native dependency and license review remains separate. Preserve the old local release-local directory and download the existing draft assets to a separate private backup before removing old draft files; do not overwrite evidence. The new Mac Homebrew assembly writes a candidate-bound archive checksum record; the draft source script refuses old or mismatched candidates. Existing archive downloads may be reused only after exact hash verification by collect-sources. No new public tag or release is needed. Retained installer validation uses the new asset metadata and original build run; see the validation workflow.

### Reviewed Rust maintenance warnings (2026-12-05)

Preflight run [47541420410](https://github.com/gravouilj/pdf-minimal/actions/runs/47541420410) passed the image/EXIF, Python package and frontend checks on both systems; OSV stopped before the frozen-worker test. Four findings are RustSec INFO/unmaintained notices: [chrono 0.4.45](https://rustsec.org/advisories/RUSTSEC-2026-0543.html), [zbus_names 4.3.5](https://rustsec.org/advisories/RUSTSEC-2026-0371.html), [zvariant 5.15.1](https://rustsec.org/advisories/RUSTSEC-2026-0370.html), and [zvariant_derive 5.15.1](https://rustsec.org/advisories/RUSTSEC-2026-0372.html). Cargo.lock traces chrono through serde_with and the three D-Bus crates through zbus 5 / tauri-plugin-opener; the lock alone does not establish target-specific compilation. No particular vulnerability is described by these notices. They remain visible as maintenance warnings, not a clean bill of health. The policy matches exact ecosystem, package, locked version, advisory ID and reviewed OSV modified timestamp, and expires at 2027-01-05 UTC. Missing or changed revision, new findings, changed package version, service failure and expiry remain blocking. Review target-specific dependency graphs, upstream migrations and these warnings before publication; do not renew without a new review. This does not resolve other security or source/license requirements and does not approve any existing installer.

### Automated rebuild of both unpublished 1.0.0 candidates

The Windows and macOS candidate workflows now run once on main when their workflow files change. They repeat the strict dependency audit and native runtime tests, assemble matching source/notice archives, and verify exact local and GitHub asset digests. Both stage only in the original unpublished 1.0.0 draft. All new bytes for a platform are uploaded and verified under temporary names before canonical filenames are moved. Old assets are preserved under `superseded-<asset-id>-` names, never deleted by these workflows. Remove superseded and staging assets plus draft-only review files only after review and before public distribution. Never publish while either workflow is running. A hosted runner is not an interactive clean end-user machine; source archive generation does not establish legal compliance. No public release is created or published by these jobs.
