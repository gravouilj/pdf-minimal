# PDF Minimal 1.1.0 — additional source and license information

**Review supplement — not a complete distribution package or release clearance.** This document accompanies the exact retained build `d96616976b40a75f04c2abff123efffb7bc3b606`. The two original platform source archives remain unchanged. Preserve their original notices and sources together with the additional materials here. The release reviewer must complete missing attributions, native source completeness and applicable platform rights before distribution.

## Source access / Accès aux sources

The application is GNU AGPL-3.0-only. Third-party components retain their own licenses. For the matching approved installer, obtain its platform-specific source ZIP alongside it on the official release page. The archive contains the exact application source and collected upstream inputs, including CPython, Ghostscript inputs, original notices and supplemental Rust sources. This supplement does not assert completeness of the corresponding-source set.

## GNU libraries on Mac

GNU gettext 1.0 libintl: LGPL-2.1-or-later. GNU libidn 1.44 C library: LGPL-3.0-or-later or GPL-2.0-or-later. See the accompanying exact license texts and the source and build recipes inside the original Mac ZIP, under homebrew-sources.zip. Recipients retain their rights to modify and replace the libraries and debug modifications. See MAC-LGPL-REPLACEMENT-GUIDE.md and the exact tested example script. These instructions were demonstrated on the retained ARM64 candidate. They do not require changing ordinary installation security settings.

## Mozilla Public License 2.0 sources

Exact upstream source locations for the five MPL-2.0 Rust packages recorded on both platforms. Each archive was verified against the locked SHA-256 in run 47653788510. The full license is available at https://www.mozilla.org/en-US/MPL/2.0/. Preserve the original license headers. Selectors is also included in the original platform source ZIPs.

| Package | Source | SHA-256 |
| --- | --- | --- |
| cssparser 0.38.0 | https://static.crates.io/crates/cssparser/cssparser-0.38.0.crate | `11119743ad110e8c1bdccd930d7f5c30c99e5fc76a7b63ec9807e84eef0c5f59` |
| cssparser-macros 0.7.1 | https://static.crates.io/crates/cssparser-macros/cssparser-macros-0.7.1.crate | `d045de693cb712d0b22c6a64be5b953f67b3ce00ab5ad3dd5d8b441886ab8e1a` |
| dtoa-short 0.3.5 | https://static.crates.io/crates/dtoa-short/dtoa-short-0.3.5.crate | `cd1511a7b6a56299bd043a9c167a6d2bfb37bf84a6dfceaba651168adfb43c87` |
| option-ext 0.2.0 | https://static.crates.io/crates/option-ext/option-ext-0.2.0.crate | `04744f49eae99ab78e0d5c0b603ab218f515ea8cfe5a456d7629ad883a3b6e7d` |
| selectors 0.41.0 | https://static.crates.io/crates/selectors/selectors-0.41.0.crate | `8322aebea94a6cc288ff884e8a49bdbceef60206c400c6c46d22e62fc4fd91a6` |

## Additional notices

The notices/ folder preserves additional exact upstream license files already collected in review, including the GNU libraries, OpenSSL, zlib-ng, Little CMS, and common notices for Rust components. The original source ZIPs contain other applicable notices; this supplement is additive, not a replacement. The CPython Windows CRT conditions are provided as reference only; their inclusion does not establish a redistribution grant or user acceptance. The objc2 common notice identifies license alternatives and an SDK-derived-content caveat; missing specific attributions and platform terms still require review.

## Integrity / Intégrité

The original four candidate asset digests are recorded in SHA256SUMS-original.txt. The supplement has no installer, no private user documents, and no new binary. Do not treat this file as legal approval to distribute the retained candidate.
