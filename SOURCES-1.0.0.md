# PDF Minimal 1.0.0 — retained security-rebuild candidate source map

**Status: unpublished draft; not yet approved for public redistribution.** The current canonical assets replace the older Pillow 12.3.0 binaries. Never publish the assets named `superseded-*`. Both current installers use CPython 3.15.2, Pillow 13.0.0 and Ghostscript 10.08.0.

## Current exact candidate provenance (2026-12-05)

| Platform | Exact application/build source revision | Successful build |
| --- | --- | --- |
| macOS ARM64 | [090f08378b63c1d686628c899b7b5c24adc960bc](https://github.com/gravouilj/pdf-minimal/tree/090f08378b63c1d686628c899b7b5c24adc960bc) | [47543532006](https://github.com/gravouilj/pdf-minimal/actions/runs/47543532006) |
| Windows x64 | [c9af140e7020481c9241e70de930d157041b207c](https://github.com/gravouilj/pdf-minimal/tree/c9af140e7020481c9241e70de930d157041b207c) | [47542326087](https://github.com/gravouilj/pdf-minimal/actions/runs/47542326087) |

The independent validation verified the build ancestry and that the difference between these commits is confined to the source collector and packaging/validation workflows. The actual application and dependency inputs are identical.

| Retained canonical asset | Bytes | SHA-256 |
| --- | ---: | --- |
| PDF-Minimal-1.0.0-macOS-arm64.dmg | 46011592 | `de2d5e87bbe38c25e579d457e140d3c42ef489373069d68e3e8bad9a7d4645ac` |
| PDF-Minimal-1.0.0-Windows-x64.exe | 39902026 | `5000e037098e26c0b34a53aef426a07cc87a8cec8d7adc0e70dc31dbf9baf054` |
| PDF-Minimal-1.0.0-macOS-arm64-sources.zip | 235173243 | `5640d64c16e4d480ddf19363bd08129253b3b6a0d4ae86022a5f15c1f4556766` |
| PDF-Minimal-1.0.0-Windows-x64-sources.zip | 136687711 | `8bfc86669da2d70beb791484b7a52566797071c5a78f7fb1b0853ee3e9cbad26` |

The source archives contain the actual platform build revisions. Both builds and the GitHub asset metadata agree on these digests. The macOS collector verified 30 recipe source/resource inputs, with zero failed or manually unresolved entries. Python source distributions were found for every recorded Python package (8 Mac, 9 Windows). The Cargo/npm separate-file notice gaps are unchanged from the previous builds and the supplemental notices are already present in both application-source trees; see [third-party notices](third-party-notices/README.md).

Independent [validation 47544283207](https://github.com/gravouilj/pdf-minimal/actions/runs/47544283207) passed the exact Windows installer installation, GUI startup and relocated worker tests, and exact macOS DMG mounting, signature integrity, resource hashes, installed worker tests and application startup process check. The source job initially stopped on the Windows archive text byte comparison. The source job of [validation 47545626211](https://github.com/gravouilj/pdf-minimal/actions/runs/47545626211) passed on both archives, checking exact installer/source hashes, Git source revisions, five named application/dependency text files (Windows differences were CRLF only), exact Pillow wheel hashes and wheel SBOM records. No binaries or archives were changed to correct the verifier. These are hosted-runner tests, not human testing on independent physical end-user machines.

Exact Pillow wheels: macOS ARM64 `04a63720f79e22fd54d897c233a68314c50ca0603360f54ce2bd5db8f0f43782`; Windows AMD64 `d4737f50d23ddd11d6685faacbb9252887dde0bc7997127757247983d74399d6` (SHA-256).

## Remaining release gate

Review actual native dependency notices, corresponding-source availability, LGPL replacement/relinking where applicable, and platform runtime redistribution terms. Structural source checks are not legal clearance. Verify the intended end-user installation scope and disclose lack of commercial signing/notarization. Before publication remove all superseded/staged assets and both draft-only review JSON files; preserve evidence privately. Publish only the canonical reviewed assets and matching checksum files after the final approval; synchronize the public download catalogue afterwards. No release publication is authorized by this document.

---

## Historical superseded Pillow 12.3.0 candidate evidence (do not distribute)

> **Do not distribute the recorded Pillow 12.3.0 candidates.** This is historical evidence only. The next candidate requires Pillow 13.0.0 and CPython 3.15.2. Replace the exact hashes, commits and source references after new builds; do not reuse old installer or archive hashes.

This map records the exact **reviewed candidates**, not a released product or a certification of license compliance. The two tested candidate installers are attached to the unpublished release draft; no public installer is available yet. Preserve matching source and notices for each final binary and update this map if any binary is rebuilt. Do not publish raw build receipts or local reports.

## Application source and build provenance

| Candidate | Exact source revision | Recorded installer size (bytes) | Recorded SHA-256 |
| --- | --- | ---: | --- |
| macOS ARM64 | [Source tree](https://github.com/gravouilj/pdf-minimal/tree/68c4d9de0380f0bfc3597b81b15ebfefc6a03cdb) · [ZIP](https://github.com/gravouilj/pdf-minimal/archive/68c4d9de0380f0bfc3597b81b15ebfefc6a03cdb.zip) | 45273754 | `48e9567587f5331f3dca71927cb8929f2bb0689b6609ed53bfa2ba0c06221791` |
| Windows x64 | [Source tree](https://github.com/gravouilj/pdf-minimal/tree/077765e8c6dc3b814f5b65558d0c136b2b9feaf2) · [ZIP](https://github.com/gravouilj/pdf-minimal/archive/077765e8c6dc3b814f5b65558d0c136b2b9feaf2.zip) | 38719855 | `b85d88a2ae1f60667f4a4fcc11de1ab25462366e69a152986a3a681aa8b9d9fb` |

Both inventories record clean Git builds. The [Windows CI run](https://github.com/gravouilj/pdf-minimal/actions/runs/47535154298) succeeded, including installation, installed runtime hash checks and engine smoke tests; its tested installer and source archive were retained in the unpublished v1.0.0 release draft. The macOS candidate was built locally. The two build commits differ in packaging/evidence procedures; the release must identify each actual source commit independently of the shared release tag. The exact source trees include build scripts, npm and Cargo locks. Review the licenses and source availability of dependencies listed in those locks; do not treat the locks as a complete third-party notice set.

## Ghostscript and Homebrew inputs

Both platforms use Ghostscript 10.08.0. Windows uses the official upstream installer payload, with [same-version upstream source](https://github.com/ArtifexSoftware/ghostpdl-downloads/releases/download/gs10080/ghostpdl-10.08.0.tar.xz) SHA-256 `94943e3c4adb7115d132b3c28b913672f2e62e6a9d802f7e754e716b1634174a`. The Windows build verifies and copies upstream LICENSE and doc/COPYING. Review upstream build inputs, bundled fonts, embedded dependencies and Windows redistribution terms.

The macOS report records 21 installed formula snapshots and 30 verified literal archive, patch and resource inputs. The local review ZIP contains 113 entries, including recipes and notices; its reported SHA-256 is `cd21ebfa2d5c19b1220d6749196f6bfdeae02ed91ec0b1e49ecaf155cc3d96c1`. It is not published. Some inputs are test-only resources, not necessarily redistributed runtime data. The list records the actual verified files, not proof that all inputs or build options have been captured.

| Formula | Source or resource | Recorded SHA-256 |
| --- | --- | --- |
| brotli-1.2.1 | [v1.2.1.tar.gz](https://github.com/google/brotli/archive/refs/tags/v1.2.1.tar.gz) | `98d35d11a78dc453aebb7d10c3748f3f73ff78c8267c0dc697b8631f67bf7e8f` |
| fontconfig-2.18.4 | [fontconfig-2.18.4.tar.gz](https://gitlab.freedesktop.org/fontconfig/fontconfig/-/archive/2.18.4/fontconfig-2.18.4.tar.gz) | `cecf4125622ed674d5630b6deaeff43e3695afe197bdcc560363a1820d858112` |
| freetype-2.15.0 | [freetype-2.15.0.tar.xz](https://downloads.sourceforge.net/project/freetype/freetype2/2.15.0/freetype-2.15.0.tar.xz) | `93cd47eb719c325107f2d3cf087d06299e944c3b48a40b55537302304dea1dd5` |
| gettext-1.0 | [gettext-1.0.tar.gz](https://ftpmirror.gnu.org/gnu/gettext/gettext-1.0.tar.gz) | `85d99b79c981a404874c02e0342176cf75c7698e2b51fe41031cf6526d974f1a` |
| ghostscript-10.08.0 | [ghostpdl-10.08.0.tar.xz](https://github.com/ArtifexSoftware/ghostpdl-downloads/releases/download/gs10080/ghostpdl-10.08.0.tar.xz) | `94943e3c4adb7115d132b3c28b913672f2e62e6a9d802f7e754e716b1634174a` |
| ghostscript-10.08.0 | [ghostscript-fonts-std-8.11.tar.gz](https://downloads.sourceforge.net/project/gs-fonts/gs-fonts/8.11%20%28base%2035%2C%20GPL%29/ghostscript-fonts-std-8.11.tar.gz) | `0eb6f356119f2e49b2563210852e17f57f9dcc5755f350a69a46a0d641a0c401` |
| giflib-6.1.3 | [giflib-6.1.3.tar.gz](https://downloads.sourceforge.net/project/giflib/giflib-6.x/giflib-6.1.3.tar.gz) | `b65b66b99f0424b93525f987386f22fc5efb9da2bfc92ad4a532249aaffbab0e` |
| jbig2dec-0.20 | [jbig2dec-0.20.tar.gz](https://github.com/ArtifexSoftware/jbig2dec/releases/download/0.20/jbig2dec-0.20.tar.gz) | `7b63ff6470289547e7a3a0f145cb8ea6c2afffdd65645b7d87d3b7febc96fb3a` |
| jbig2dec-0.20 | [testJBIG2.jb2](https://github.com/apache/tika/raw/master/tika-parsers/src/test/resources/test-documents/testJBIG2.jb2) | `40764aed6c185f1f82123f9e09de8e4d61120e35d2b5c6ede082123749c22d91` |
| jpeg-turbo-3.2.1 | [libjpeg-turbo-3.2.1.tar.gz](https://github.com/libjpeg-turbo/libjpeg-turbo/releases/download/3.2.1/libjpeg-turbo-3.2.1.tar.gz) | `c27ad72a68da151177929aa969ae773a2da5ac2af9ce946079314fdac8cece7f` |
| leptonica-1.87.0 | [leptonica-1.87.0.tar.gz](https://github.com/DanBloomberg/leptonica/releases/download/1.87.0/leptonica-1.87.0.tar.gz) | `c73363397f96eb1295602bf44d708a994ad42046c791bf03ea0505d829bdb6a7` |
| libarchive-3.8.11 | [libarchive-3.8.11.tar.xz](https://www.libarchive.org/downloads/libarchive-3.8.11.tar.xz) | `a3dc0872b1b39da34dc18ef1b944f0f11ffd37425d70ae04be679279f1cf43d2` |
| libb2-0.98.1 | [libb2-0.98.1.tar.gz](https://github.com/BLAKE2/libb2/releases/download/v0.98.1/libb2-0.98.1.tar.gz) | `53626fddce753c454a3fea581cbbc7fe9bbcf0bc70416d48fdbbf5d87ef6c72e` |
| libb2-0.98.1 | [configure-big_sur.diff](https://raw.githubusercontent.com/Homebrew/formula-patches/03cf8088210822aa2c1ab544ed58ea04c897d9c4/libtool/configure-big_sur.diff) | `35acd6aebc19843f1a2b3a63e880baceb0f5278ab1ace661e57a502d9d78c93c` |
| libidn-1.44 | [libidn-1.44.tar.gz](https://ftpmirror.gnu.org/gnu/libidn/libidn-1.44.tar.gz) | `499608bab3a65650a0ea52888c13a8deebe3f71408e319acd9ec52e02eb13959` |
| libpng-1.6.59 | [libpng-1.6.59.tar.xz](https://downloads.sourceforge.net/project/libpng/libpng16/1.6.59/libpng-1.6.59.tar.xz) | `d80dd2a38a37f803cb9b6ac7b14bd6e74ddc3b654780a8380bdf93523fdb4389` |
| libpng-1.6.59 | [pngtest.png](https://src.fedoraproject.org/rpms/libpng/raw/49e9a06ca115aaa911dd3419ee79c1870d1428fb/f/pngtest.png) | `f925a657a5343cfb724414c01e87afd4d60b1f82a46edc0e11f016a126f84064` |
| libtiff-4.7.2 | [tiff-4.7.2.tar.gz](https://download.osgeo.org/libtiff/tiff-4.7.2.tar.gz) | `672bd7d10aee4606171afb864f3570b83340f6a33e2c186dc0512f7145ffdf6a` |
| little-cms2-2.20 | [lcms2-2.20.tar.gz](https://downloads.sourceforge.net/project/lcms/lcms/2.20/lcms2-2.20.tar.gz) | `18ff5504fa9cc8a2b1f3591180d90ead16c8a2ea78e530523b46eab70e1ca6b9` |
| lz4-1.11.1 | [v1.11.1.tar.gz](https://github.com/lz4/lz4/archive/refs/tags/v1.11.1.tar.gz) | `683fed08a844ad012196381e40badf80c0bbe4962959761416d41c9e67d77ec7` |
| openjpeg-2.5.4_1 | [v2.5.4.tar.gz](https://github.com/uclouvain/openjpeg/archive/refs/tags/v2.5.4.tar.gz) | `a695fbe19c0165f295a8531b1e4e855cd94d0875d2f88ec4b61080677e27188a` |
| openjpeg-2.5.4_1 | [91d08b11a72764f6d199f32fa0c1b1abd4edc2ad.patch](https://github.com/uclouvain/openjpeg/commit/91d08b11a72764f6d199f32fa0c1b1abd4edc2ad.patch?full_index=1) | `40648d63bfbb0f6c3a41cb9425ac48c396772c3527fff4b2979b07f42aaea6b8` |
| openjpeg-2.5.4_1 | [839936aa33eb8899bbbd80fda02796bb65068951.patch](https://github.com/uclouvain/openjpeg/commit/839936aa33eb8899bbbd80fda02796bb65068951.patch?full_index=1) | `d06af7a5e1681bb602e71bc1724718ff07f49aace9d841164658d72b1cfe7d5d` |
| tesseract-5.5.5 | [5.5.5.tar.gz](https://github.com/tesseract-ocr/tesseract/archive/refs/tags/5.5.5.tar.gz) | `b02cf6f37cfc95be5bf7e4b2d39e51997b1ac41f7beb4e2bd16777bb67561c79` |
| tesseract-5.5.5 | [eng.traineddata](https://github.com/tesseract-ocr/tessdata_fast/raw/4.1.0/eng.traineddata) | `7d4322bd2a7749724879683fc3912cb542f19906c83bcc1a52132556427170b2` |
| tesseract-5.5.5 | [osd.traineddata](https://github.com/tesseract-ocr/tessdata_fast/raw/4.1.0/osd.traineddata) | `9cf5d576fcc47564f11265841e5ca839001e7e6f38ff7f7aacf46d15a96b00ff` |
| tesseract-5.5.5 | [eurotext.tif](https://raw.githubusercontent.com/tesseract-ocr/test/6dd816cdaf3e76153271daf773e562e24c928bf5/testing/eurotext.tif) | `7b9bd14aba7d5e30df686fbb6f71782a97f48f81b32dc201a1b75afe6de747d6` |
| webp-1.6.0 | [libwebp-1.6.0.tar.gz](https://storage.googleapis.com/downloads.webmproject.org/releases/webp/libwebp-1.6.0.tar.gz) | `e4ab7009bf0629fd11982d4c2aa83964cf244cffba7347ecd39019a9e38c4564` |
| xz-5.8.4 | [xz-5.8.4.tar.gz](https://github.com/tukaani-project/xz/releases/download/v5.8.4/xz-5.8.4.tar.gz) | `0014c7886930454fe8bd4228665b51af55eeae560ea135c9c4cd33f55b2591d9` |
| zstd-1.6.0 | [v1.6.0.tar.gz](https://github.com/meta/zstd/archive/refs/tags/v1.6.0.tar.gz) | `289bb207935e5b4f241239f9832e665fa6b9636c3f87f479e125371e13842b8e` |

The additional [Leptonica notice](third-party-notices/leptonica-1.87.0.txt) is the upstream notice tied to the exact 1.87.0 archive, preserved verbatim.

## Python and packaged worker

CPython: macOS [3.15.2 upstream source](https://github.com/python/cpython/tree/v3.15.2); Windows [3.13.17 upstream source](https://github.com/python/cpython/tree/v3.13.17). These upstream tags are starting points, not proof of the exact distribution build configuration. CPython notices are inventoried on both platforms. Review its bundled native libraries and platform-specific build/distribution terms.

The installed Python package versions include build-time tools and are not a claim that every package is redistributed.

| Package | macOS | Windows |
| --- | --- | --- |
| altgraph | [0.17.5](https://pypi.org/project/altgraph/0.17.5/#files) | [0.17.5](https://pypi.org/project/altgraph/0.17.5/#files) |
| macholib | [1.16.4](https://pypi.org/project/macholib/1.16.4/#files) | — |
| packaging | [26.4](https://pypi.org/project/packaging/26.4/#files) | [26.4](https://pypi.org/project/packaging/26.4/#files) |
| pefile | — | [2024.8.26](https://pypi.org/project/pefile/2024.8.26/#files) |
| pillow | [12.3.0](https://pypi.org/project/pillow/12.3.0/#files) | [12.3.0](https://pypi.org/project/pillow/12.3.0/#files) |
| pyinstaller | [6.22.3](https://pypi.org/project/pyinstaller/6.22.3/#files) | [6.22.3](https://pypi.org/project/pyinstaller/6.22.3/#files) |
| pyinstaller-hooks-contrib | [2026.10](https://pypi.org/project/pyinstaller-hooks-contrib/2026.10/#files) | [2026.10](https://pypi.org/project/pyinstaller-hooks-contrib/2026.10/#files) |
| pypdf | [7.2.0](https://pypi.org/project/pypdf/7.2.0/#files) | [7.2.0](https://pypi.org/project/pypdf/7.2.0/#files) |
| pywin32-ctypes | — | [0.2.3](https://pypi.org/project/pywin32-ctypes/0.2.3/#files) |
| setuptools | [84.2.1](https://pypi.org/project/setuptools/84.2.1/#files) | [84.2.1](https://pypi.org/project/setuptools/84.2.1/#files) |

The PyPI release pages identify version-specific artifacts and source distributions. Exact wheel hashes are retained in the private build inventories. They do not establish native code provenance by themselves. In particular, see [Pillow 12.3.0 source](https://github.com/python-pillow/Pillow/tree/12.3.0), [wheel build instructions](https://github.com/python-pillow/Pillow/blob/12.3.0/wheels/README.md), [wheel dependency notices](https://github.com/python-pillow/Pillow/tree/12.3.0/wheels/dependency_licenses) and [Windows build recipe](https://github.com/python-pillow/Pillow/blob/12.3.0/winbuild/build_prepare.py). The Pillow license files in the local build reports contain bundled-library notices; review the actual text against the native binary contents, including statically linked libraries. Do not assume Ghostscript's Homebrew library versions are the same as Pillow's wheel libraries.

## Publication gates

- Resolve the exact corresponding-source and notice obligations for the actual frozen worker, Pillow wheel build dependencies, CPython native components, Rust/JS dependencies, Ghostscript and fonts. Keep equivalent, durable source access alongside distributed binaries (AGPL section 6).
- Confirm any LGPL replacement/relinking requirements and proprietary runtime redistribution conditions; review dependency security advisories.
- The tested Windows installer and source/notice archive are retained in the draft; test that installer on a clean end-user Windows PC. Validate the final Mac installer on a separate clean target or supported test environment.
- Explain that installers are not commercially signed/notarized, and Windows setup may require internet for WebView2. Do not claim untested OS/architecture compatibility.
- Attach reviewed files and source references to the stable release only after approval. Keep the download catalogue generated from actual published assets.

See [distribution](DISTRIBUTION.md), [release audit](RELEASE-AUDIT.md), [release process](RELEASE-PROCESS.md) and [AGPLv3](https://www.gnu.org/licenses/agpl-3.0.html).

## Draft assets — checked against GitHub release metadata

The following four files are present in draft v1.0.0. The digest column is the SHA-256 reported by GitHub for each uploaded asset; the Windows installer and source archive digests also match the successful delivery job's report. Neither the draft nor these hashes constitute approval for redistribution.

| Asset | Bytes | SHA-256 |
| --- | ---: | --- |
| PDF-Minimal-1.0.0-macOS-arm64.dmg | 45273754 | `48e9567587f5331f3dca71927cb8929f2bb0689b6609ed53bfa2ba0c06221791` |
| PDF-Minimal-1.0.0-Windows-x64.exe | 38719855 | `b85d88a2ae1f60667f4a4fcc11de1ab25462366e69a152986a3a681aa8b9d9fb` |
| PDF-Minimal-1.0.0-macOS-arm64-sources.zip | 235432048 | `67d0d3da82058113a9db3d1e203d46e28d8bd933f80541bf3a577baa3e1e989a` |
| PDF-Minimal-1.0.0-Windows-x64-sources.zip | 136636483 | `864843803b64e03c9582ae0eecd4dda3bb9eeaeba69dbcb49b009a0ace3759f7` |

Each file has its matching .sha256 sidecar. The two platform-specific review JSON files are draft-only and must be removed after review, before publication. The Windows archive includes nine Python package source records, 253 Cargo package records and 20 npm package records. Its automatic notice collector did not find separate notices for alloc-stdlib 0.3.0, selectors 0.41.0, tauri-plugin 2.8.0, webview2-com 0.39.1, webview2-com-macros 0.8.1, webview2-com-sys 0.39.1, @rolldown/binding-win32-x64-msvc 1.3.4 and @tauri-apps/cli-win32-x64-msvc 2.13.0. This means the collector did not locate separate files, not that these packages have no license or that they are all redistributed at runtime. Review the exact package sources and actual distribution scope. Native Pillow/CPython dependencies and the Mac review report still require final review. No further build is required merely to correct documentation or supply accompanying notices.

Both draft review reports now match the uploaded binary and source archive hashes. macOS reports 245 Cargo records, 20 npm records and 8 Python records; Windows reports 253 Cargo records, 20 npm records and 9 Python records. The consolidated [supplemental third-party notices](third-party-notices/README.md) record the 19 distinct Rust source packages and 4 npm build packages flagged by the separate-file collector, with recovered upstream notice texts and exact lockfile references. The outstanding publication requirements remain explicit; this is not a complete license clearance.
