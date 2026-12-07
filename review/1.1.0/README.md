# PDF Minimal 1.1.0 — third-party release review, 2026-12-06

Status: review open, no release authorization. No app, engine, dependency, installer, source archive or tag changes in this branch.

## Candidate identification

Draft release 470621686, v1.1.0, exact build d96616976b40a75f04c2abff123efffb7bc3b606. Run 47563406091 passed all four jobs. The retained metadata matches the four build output hashes. Candidate bytes and the source archives must remain paired; do not rebuild merely to update accompanying documentation.

| Asset | SHA-256 |
| --- | --- |
| macOS ARM64 DMG | a29f17396815dfb5fa2ace6bf41aa86a8463f4ee863fea1f1ffc8156f72758cd |
| macOS ARM64 sources ZIP | 96816fdd51df78b8e50c468cbacaa6058e79683a52d19b97889fe412694d8bd3 |
| Windows x64 EXE | 58a3a6edf6004341fdf5841c32be9eb329790c858356f59dcb5e457604128f8c |
| Windows x64 sources ZIP | 580bf88840cc2a7e3e6ebd6439057e00815901125e95f1b14e6ed8a691e5f520 |

Founder reports installing and successfully opening/using the 1.1.0 Mac app on 2026-12-06; screenshots show v1.1.0 and the compression UI. This does not establish all offline scenarios, verified user download hash or Windows usability. Main action partly obscured by sticky footer at initial window size; scroll reveals it. Treat as separate UX issue, do not silently rebuild the candidate.

## Reviewed primary licensing sources

| Component and scope | Verified term / source | Remaining action |
| --- | --- | --- |
| PDF Minimal, Ghostscript 10.08.0 | AGPL-3.0; https://artifex.com/licensing | Preserve notices, corresponding source including patches/build instructions, equivalent public access when released. Windows upstream source archive and Mac Homebrew input archive are recorded; check source completeness including fonts. No paid Ghostscript license is inherently required if AGPL conditions are satisfied. |
| pypdf 7.2.0 | BSD-3-Clause, exact https://github.com/py-pdf/pypdf/blob/7.2.0/LICENSE | Preserve copyright, conditions and disclaimer in accompanying materials. |
| Pillow 13.0.0 | MIT-CMU, exact https://github.com/python-pillow/Pillow/blob/13.0.0/LICENSE | Preserve Pillow notices and every applicable native dependency notice; main license is not clearance of all codecs. |
| PyInstaller 6.22.3 | GPL-2.0-or-later with bootloader exception; Apache-2.0 runtime hooks/modules, exact https://github.com/pyinstaller/pyinstaller/blob/v6.22.3/COPYING.txt | Exception permits bundling with other applications; preserve applicable notices, check modifications and third-party terms. |
| CPython 3.15.2 | Python license plus component terms; Windows extra conditions in exact https://github.com/python/cpython/blob/v3.15.2/PC/crtlicense.txt (verbatim copy beside this file) | Review actual platform-native dependencies and Windows grant/acceptance below. |
| Rust / Tauri | Current source collector recorded 245 Mac and 253 Windows Rust graph packages, supplemental 19 exact crates pinned. Prior 1.0.0 graph found MPL-2.0 cssparser, cssparser-macros, dtoa-short, option-ext, selectors; not proof of actual 1.1 inclusion. | Check 1.1 source-index license expressions, MPL covered source availability and notices, original source headers, build inputs, not merely lockfile declarations. |
| Mac libidn/libintl | Actual build log names libidn.12.dylib and libintl.8.dylib and shows install_name_tool changes and ad-hoc re-signing. Libidn C library dual GPL-2.0-or-later / LGPL-3.0-or-later (https://github.com/libidn/libidn); GNU gettext libintl is LGPL (https://www.gnu.org/software/gettext/manual/gettext.html). | Verify exact source tarballs, recipes, GPL/LGPL text and notices from actual archive. Document and validate relinking/replacement with an interface-compatible modified library or another compliant source/relink route. Do not prohibit such modification. https://www.gnu.org/licenses/lgpl%2Bgpl-3.0-standalone.html |
| Microsoft WebView2 | Tauri downloadBootstrapper, not full runtime bundled. https://learn.microsoft.com/en-us/microsoft-edge/webview2/concepts/distribution | Review applicable runtime/bootstrapper terms and missing-runtime setup; document possible initial internet requirement. |

## Pillow/native evidence and limitations

Run 47563406091 reports both platform wheel hashes equal to the exact wheels independently read in run 47545626211:
- macOS 04a63720f79e22fd54d897c233a68314c50ca0603360f54ce2bd5db8f0f43782
- Windows d4737f50d23ddd11d6685faacbb9252887dde0bc7997127757247983d74399d6

The earlier wheel SBOM includes entries for FreeType, HarfBuzz, libavif, JPEG-turbo, TIFF, WebP, XCB, Little CMS, OpenJPEG, zlib, FriBiDi and libimagequant among others. This is a list of wheel SBOM claims, NOT the worker's linked-library inventory. In particular official Pillow docs say the standard wheels do not bundle FriBiDi itself and do not enable libimagequant: https://pillow.readthedocs.io/en/stable/installation/building-from-source.html . The actual 1.1 Mac worker inventory includes libavif, libjpeg, liblcms2, libopenjp2, libtiff, libwebp, libxcb and several other dylibs; Windows native dependencies may be statically linked into .pyd files, so absence of a DLL name cannot establish absence of code. The exact wheel build recipes are available at https://github.com/python-pillow/Pillow/tree/13.0.0/wheels and https://github.com/python-pillow/Pillow/blob/13.0.0/winbuild/build_prepare.py . Inspect included wheel LICENSE and codec notices, resolve discrepancies between reported codec versions and SBOM versions. Gather exact native source/build inputs where required. PSF/CPython sources do not by themselves resolve OpenSSL, libffi and other component obligations.

Mac build log reports 21 Homebrew recipes, 30 verified source/resource inputs. Verify actual ZIP paths and license text rather than assuming these counts alone establish sufficiency. Review GPL/LGPL terms for each actually included component, including modifications to binary load paths and signing. The absence of bundled HEIF/HEVC decoder names in the worker is consistent with the system decoder design; do not infer general patent clearance.

## Windows gate

The exact retained worker contains VCRUNTIME140.dll, VCRUNTIME140_1.dll, ucrtbase.dll, api-ms-win-* DLLs and python315.dll. CPython's PC/crtlicense.txt states that Microsoft Distributable Code can be embedded in linked executable/library files, and requires downstream distributors and external end users to agree to protective terms. Removing a few standalone DLLs does not establish that the embedded code is absent. Microsoft guidance (https://learn.microsoft.com/en-us/cpp/windows/redistributing-visual-cpp-files and https://learn.microsoft.com/visualstudio/releases/2022/redistribution) requires the applicable license and listed redistributable files. Establish the exact grant for our build/distribution, preserve Microsoft notices, and review how downstream acceptance applies, including silent package-manager installation. Do not add a blanket EULA restricting the AGPL-covered work. Visual Studio Community eligibility for open-source development alone is not proof of all downstream conditions. Obtain qualified review or written clarification if necessary.

Separately, WinGet v1.0.0 direct NSIS installation and actual async uninstallation succeeded on run 47643637464; WinGet timed out with SmartScreen processes and a dialog. Possible unsigned/reputation issue, not definitively diagnosed. Do not disable protections. WinGet admission is not a prerequisite for GitHub release. Do not represent v1.1 as WinGet-validated.

## Specific remaining release decisions

1. Inspect both retained source archives: real license paths/text, exact application and source pairing, source-index expressions, upstream sources and recipe coverage, not just counts.
2. Mac: complete source/notice and LGPL replacement/relink review, verify Apple SDK/platform component terms. Candidate-specific Mac release can be considered independently only after those requirements are met. Preserve all retained assets; do not accidentally publish the Windows EXE via the shared draft.
3. Windows: settle Microsoft CRT grant and acceptance plus common third-party obligations, then verify the exact final installer on an ordinary Windows machine. If new installer or dependency changes are needed, produce a distinct matched candidate and rerun appropriate checks; never overwrite existing reviewed bytes.
4. Only after approval, publish the appropriate platform binaries and corresponding source/notice material together, clearly describe supported versions and limitations, then update website and launch material. No new public binaries or source assets now.

The read-only inspection utility beside this review accepts the exact two source ZIPs already in the draft; it checks hashes and prints scoped findings without executing/extracting third-party programs. No token, network or filesystem writes required. Its output is evidence for review, not a compliance certificate.

Local usage after downloading both **sources.zip** files from the unpublished draft into the same folder: `python3 scripts/review-1.1.0-licenses.py ~/Downloads`. The output contains license markers and source records only; retain privately until reviewed. No source ZIP need be uploaded to a chat. The script does not read or execute the installers.

## Local archive check completed

Both retained source archives passed the founder's local inspection on 2026-12-06. See [specific findings and pinned MPL source references](LOCAL-ARCHIVE-FINDINGS.md). This supersedes the pending local archive inspection step, not the remaining manual licensing decisions. Do not request identical integrity checks again.

## Targeted follow-up

[Notice supplement](NOTICES-SUPPLEMENT.md), [Mac replacement validation plan](MAC-LGPL-VALIDATION.md) and [Windows redistribution decision questions](WINDOWS-REDISTRIBUTION-DECISION.md) are prepared. The separate public-source workflow verifies five MPL crates and exact GNU source tarballs against pinned digests and compares notice texts; it does not download the private draft, publish or rebuild. Until its result is confirmed, only upstream tag retrieval is established. The Mac validation plan and Windows grant/acceptance review remain open.

## Confirmed practical replacement evidence and outstanding notices

Run 47653788510 verified the five exact MPL crate archives and GNU source/notice matches. Run 47668955820 demonstrated both GNU replacements in a copied, locally signed app with the unchanged frozen worker and GUI startup. The local archive inspection and these replacement checks need not be repeated for the unchanged four assets. [Recipient instructions](MAC-LGPL-REPLACEMENT-GUIDE.md) and [draft Microsoft question](WINDOWS-LICENSING-QUESTION.md) are ready for review. Remaining: inspect exact native notices and source completeness, complete the source/notice supplement for distribution and resolve the Microsoft grant/acceptance issue. No release authorization.

## Notice collection result, 2026-12-07

Run [47672109527](https://github.com/gravouilj/pdf-minimal/actions/runs/47672109527) succeeded. Both retained Pillow notices were byte-identical to their exact verified wheel LICENSE files. Of the 16 Mac crate separate-notice gaps and six Windows gaps, recursive inspection recovered two files in objc2-foundation only. The remaining 15 Mac and six Windows gaps do not imply absence of licensing terms. A separate provenance collector uses the retained crates' Cargo.toml and .cargo_vcs_info.json to retrieve candidate root and package notices from their exact upstream Git revisions (no latest-branch substitution). It records missing metadata, retrieval failures and remaining manual attribution review rather than silently marking clearance. Artifact 15997476291 contains the initial review evidence, not release material.

The exact-revision Rust notice collector passed in run 47783737337; see [Rust notice review](RUST-NOTICE-REVIEW.md) for preserved root texts, selectors MPL header evidence, and the explicit objc2 Apple SDK caveat. This resolves the upstream-reference search, not every attribution or platform-license question. See [native notice review](NATIVE-NOTICE-REVIEW.md) for the next scoped check.

## Consolidated disposition — 2026-12-07

See [FINAL-REVIEW.md](FINAL-REVIEW.md) for the current technical evidence, corrections and explicit release gates. The corrected Mac native inspection passed and the artifacts were read directly. No further generic CI loops for the same candidate. No release authorization; unresolved rights and source/notice completeness must be decided, not assumed.
