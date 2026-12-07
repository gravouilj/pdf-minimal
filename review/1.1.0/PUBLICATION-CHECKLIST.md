# Manual publication and update notification — v1.1.0

Status: preparation only; final review remains open. See FINAL-REVIEW.md. No permission to publish implied by this document.

## Before publishing

1. Resolve applicable distribution gates in FINAL-REVIEW.md and attach the complete, durable recipient source and notice package for each approved platform. Confirm interactive/offline use where still missing, especially Windows. Do not mistake the internal review archive for complete recipient notices.
2. Open draft release 470621686: https://github.com/gravouilj/pdf-minimal/releases/tag/untagged-89a94c0e64b9636f9b33 . Keep tag v1.1.0 and target d96616976b40a75f04c2abff123efffb7bc3b606. Do not target current main. Preserve exact asset names and hashes. If only Mac is cleared, preserve the Windows candidate separately in controlled storage before removing it and its source ZIP from the public-facing draft; remove Windows download and hash rows and unsupported-platform claims. Do not publish both by mistake. Do not delete the original review bytes without approval.
3. After approval, remove draft warning and internal instructions, verify release notes against actual approved assets, publish as stable (not prerelease). No synthetic test release. Do not change v1.0.0.
4. Verify public release/tag/asset URLs and digests, then refresh repository download catalogue from public releases. Website stable resolver should pick up newest compatible asset; verify actual platform-specific links. Product Hunt and other promotion only after readiness.

## Existing installations: update behavior verified from the shipped 1.0.0 revision

Exact release source: 077765e8c6dc3b814f5b65558d0c136b2b9feaf2. Files: src/updates.js, src/main.js, src-tauri/src/main.rs, UPDATES.md.

- Strict numeric stable tags; drafts and prereleases excluded. Latest compatible uploaded exact installer selected separately per platform.
- With both approved 1.1.0 assets, both platforms can detect the newer version. If only Mac is published, Windows continues to see 1.0.0 (unless another newer compatible release exists).
- Automatic checks are opt-in, on launch and at most weekly while running; no background process or immediate push. Manual checks accessible from footer and native Mac menu. Offline checks fail without disabling PDF operations.
- Installer is opened in browser by explicit click. No silent auto-install, remote executable push, user tracking or email list. Do not change opt-in behavior.
- After actual publication, check from a genuine 1.0.0 installation on each released platform, verify correct release notes and download, manually install and check displayed version. No release fabricated to test this. The public API must remain at its existing fixed URL.

The draft is still intentionally blocked. The owner performs the publication manually only after the applicable gates are met.

## Additional preparation

An additional review notice ZIP is prepared separately from the four unchanged assets. It contains the source-access guide, pinned MPL links, additional license texts, original checksums, and the tested Mac replacement script. Its filename begins with PDF-Minimal-1.1.0-review-notice-supplement; it is NOT the final complete recipient package. The draft retains its warning. The API has also returned the placeholder tag untagged-89a94c0e64b9636f9b33 for this draft. At actual release approval, explicitly confirm tag v1.1.0 and exact target d96616976b40a75f04c2abff123efffb7bc3b606; never publish the placeholder. Do not remove the review warning until the actual release gates are resolved. No new release or test rebuild.
