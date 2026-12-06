# Retained source review — founder local execution, 2026-12-06

Review only. This records the relevant results reported by the founder from scripts/review-1.1.0-licenses.py on the exact retained source ZIPs. No personal paths or raw terminal transcript included. No binary or release changes. Neither a hash match nor a keyword marker is legal clearance.

## Confirmed local results

Both archives matched the pinned SHA-256, build commit d96616976b40a75f04c2abff123efffb7bc3b606 and corresponding installer metadata. Both verified all 20 supplemental source members. The script checked archive index and application license/dependency markers, not every Python source checksum or the installer bytes themselves.

- macOS: 8 Python source records; 21 Homebrew recipe paths and 30 source/resource paths; actual libidn 1.44 and gettext 1.0 source archives present; libidn COPYING, COPYING.LESSERv2 and COPYING.LESSERv3 present. The gettext top-level COPYING has GPL marker but no LGPL marker. This does not imply the LGPL text is absent inside the included upstream tarball. Inspect exact gettext libintl license files and prepare an explicit accompanying LGPL notice.
- Windows: 9 Python source records; Microsoft Distributable Code marker present in bundled CPython LICENSE.txt, as well as in upstream CPython PC/crtlicense.txt; VCRUNTIME140.dll, VCRUNTIME140_1.dll and UCRT listed. The exact Ghostscript source member passed its hash check.
- Both platforms: Pillow notice contains MIT-CMU, GPL/LGPL, FreeType, HarfBuzz, AVIF, JPEG, TIFF, WebP and OpenJPEG markers. These are keyword findings only; review text, attribution and actual compiled dependencies. Little CMS marker absent in Windows Pillow notice despite codec information reporting 2.19; check spelling/other notices and exact wheel build before treating as omission. OpenSSL and libffi native terms must also be checked. No FriBiDi or libimagequant marker does not establish absence of code.
- Rust: five MPL-2.0 package records on both platforms; four have separate license notices and selectors 0.41.0 has a supplemental exact crate archive. 16 separate Rust notice gaps on Mac and 6 on Windows (19 unique across platforms); existing supplemental source archives and notices remain evidence, not proof all copyrights are reproduced. No undeclared license expressions reported by this scoped inspector.
- npm: recorded runtime API and plugin-dialog use MIT/Apache-2.0 alternatives; preserve the selected terms and attributions.

## Candidate-specific MPL source access

The five exact versions and checksums below come from the retained build commit's Cargo.lock and the versions match the founder's archive inspection. The selectors archive is already in both source ZIPs. Four other crates have exact registry references in the source index and separate notice files; the inspection did not establish that their source archives are physically bundled. Make these sources available under MPL-2.0 and tell recipients how to obtain them, in accordance with section 3.2. Direct source links below are derived from pinned registry records; these four downloads have NOT been independently verified in this intervention. Preserve original headers and any modifications; do not silently substitute versions.

| Crate | Exact upstream source | SHA-256 from Cargo.lock |
| --- | --- | --- |
| cssparser 0.38.0 | https://static.crates.io/crates/cssparser/cssparser-0.38.0.crate | `11119743ad110e8c1bdccd930d7f5c30c99e5fc76a7b63ec9807e84eef0c5f59` |
| cssparser-macros 0.7.1 | https://static.crates.io/crates/cssparser-macros/cssparser-macros-0.7.1.crate | `d045de693cb712d0b22c6a64be5b953f67b3ce00ab5ad3dd5d8b441886ab8e1a` |
| dtoa-short 0.3.5 | https://static.crates.io/crates/dtoa-short/dtoa-short-0.3.5.crate | `cd1511a7b6a56299bd043a9c167a6d2bfb37bf84a6dfceaba651168adfb43c87` |
| option-ext 0.2.0 | https://static.crates.io/crates/option-ext/option-ext-0.2.0.crate | `04744f49eae99ab78e0d5c0b603ab218f515ea8cfe5a456d7629ad883a3b6e7d` |
| selectors 0.41.0 | https://static.crates.io/crates/selectors/selectors-0.41.0.crate | `8322aebea94a6cc288ff884e8a49bdbceef60206c400c6c46d22e62fc4fd91a6` |

License: https://www.mozilla.org/en-US/MPL/2.0/ . See section 3.2 and https://www.mozilla.org/en-US/MPL/2.0/FAQ/ .

## Remaining review actions, not repeated builds

1. Mac: provide explicit applicable LGPL notice for gettext/libintl and libidn, confirm exact text and required source/build inputs from the already retained archives; assess and document a working compatible-library replacement/relinking route for the actual packaged binaries, including ad-hoc signing requirements. GNU LGPL terms: https://www.gnu.org/licenses/lgpl%2Bgpl-3.0-standalone.html . Do not disable platform protections.
2. Both: reconcile native codec, CPython and wheel notices with actual included binaries. Obtain exact source/build inputs as required, including native dependencies not covered by the Python sdist. Supplement missing notices and make exact MPL sources accessible; review fonts and Ghostscript corresponding-source completeness.
3. Windows: applicable Microsoft redistribution grant and downstream acceptance conditions remain unresolved. The presence of the Microsoft notice confirms disclosure, not permission or acceptance. https://learn.microsoft.com/en-us/cpp/windows/redistributing-visual-cpp-files and https://github.com/python/cpython/blob/v3.15.2/PC/crtlicense.txt . Obtain qualified review; avoid imposing Microsoft-specific restrictions on AGPL-covered code. Assess the already published 1.0.0 Windows binary independently as it contains similar runtime components.
4. Keep both retained platform candidates unchanged and unpublished until applicable conditions have been reviewed. Do not publish shared draft to release only Mac without safely separating the Windows files and matching source assets. WinGet admission is a separate issue.

The founder need not repeat the successful source-archive check. This report is documentary evidence; no legal compliance certificate.
