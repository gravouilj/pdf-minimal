# Native dependency notice review

Exact build: d96616976b40a75f04c2abff123efffb7bc3b606. Do not equate Homebrew Ghostscript library versions, CPython library versions and the Pillow wheel's bundled codec versions. They are separate build inputs, and ABI filenames do not necessarily reveal source versions.

## CPython 3.15.2 upstream recipes retrieved

The exact [Mac build-installer.py](https://github.com/python/cpython/blob/v3.15.2/Mac/BuildScript/build-installer.py) (blob 667dc433a96600da49bbcfca991b1cb4942c0a2b) declares OpenSSL 3.5.9, XZ 5.2.3, NCurses 6.5, SQLite 3.53.4 and libmpdec 4.0.1, among others. This is recipe evidence only; not all these libraries necessarily occur in the frozen worker.

The exact [PCbuild/get_externals.bat](https://github.com/python/cpython/blob/v3.15.2/PCbuild/get_externals.bat) and [python.props](https://github.com/python/cpython/blob/v3.15.2/PCbuild/python.props) declare OpenSSL 3.5.9, libffi 3.4.4, bzip2 1.0.8, xz-5.8.1.1, mpdecimal 4.0.0, zlib-ng 2.2.4. Again, recipe evidence, not proof of actual Windows inclusion or notice coverage.

OpenSSL 3.5.9 upstream source: https://github.com/openssl/openssl/releases/download/openssl-3.5.9/openssl-3.5.9.tar.gz ; the CPython Mac recipe records SHA-256 603f5602e2eef00d77fbd429d34dcd5822bb301757a1bc9cdb24c670f1eb859a. Exact [Apache-2.0 license text](https://github.com/openssl/openssl/blob/openssl-3.5.9/LICENSE.txt) retrieved as `notices/openssl-3.5.9-LICENSE.txt` (blob 49cc83d2ee29d13453188217f0e4edd70c7f842f). An upstream root NOTICE file was not found at that tag. Review any remaining attributions and the actual version before treating it as the final recipient notice.

## Targeted evidence collection

The new Mac native inspection reads the retained DMG and sources, checks their hashes, installs only hash-verified original build archive-reader wheels in a disposable venv, reads the frozen worker without launching it, and records the actual Mach-O load commands and available version strings. No app rebuild, no modified installer, no execution of extracted native code. This is an evidence collection, not a license scanner or proof of the complete source set.

Next reconcile observed native versions against the exact upstream recipes and notices. If the necessary version or license cannot be established, record it as unresolved rather than claiming that a Pillow SBOM or a CPython source archive covers all native components. Windows Microsoft grant remains a separate release decision.

The first native run [47783984235](https://github.com/gravouilj/pdf-minimal/actions/runs/47783984235) failed at the inspector's duplicate-basename guard, after reading some native version strings. The build's original inventory records unique basenames, not unique archive paths. The corrected inspector retains full archive entry identities and symbolic-link records without following them, writes binaries to uniquely indexed files and preserves the exact original selection predicate. No duplicate data are silently skipped. The corrected result is pending. No installer or source ZIP changed.

## Successful exact native inspection — final technical evidence, 2026-12-07

Run [47784442963](https://github.com/gravouilj/pdf-minimal/actions/runs/47784442963) passed. The downloaded artifact 16042659721 (NATIVE-EVIDENCE.json) was inspected directly. Worker SHA-256 7b285899f261cae5e64d7e945997c0d083fb39a8b00edc3f7f38249139235210; 81 archive records, 14 aliases, 67 actual binary records and 67 unique native basenames. OpenSSL 3.5.9 is confirmed by the libcrypto string and load graph; the Pillow zlib-ng 2.3.3 string is confirmed; libzstd has current Mach-O version 1.5.7. The actual Pillow dynamic libraries include libXau, libavif, libjpeg, lcms2, liblzma, OpenJPEG, libsharpyuv, TIFF, WebP/demux/mux, XCB and zlib-ng. The retained worker does not contain a separate _imagingft module or separately named HarfBuzz/FreeType dylibs in this inventory. This is not a proof of absence of statically linked code. A TIFF deprecation-message version string is not its actual version.

The actual wheel notice and SBOM artifact 15997476291 was read directly. Windows contains an explicit heading lcms2-2.19.1 and MIT copyright; the former keyword-based Little CMS concern was a false negative. Mac contains an LCMS2 section, with a different copyright-year range; the upstream exact lcms2.19.1 LICENSE was retrieved as a supplement. The Mac zlib section does not explicitly identify zlib-ng, although the binary does; exact zlib-ng 2.3.3 license was retrieved as a supplement. The Windows wheel already contains zlib-ng-2.3.3 and xz-5.8.4 notices. Provenance: https://github.com/zlib-ng/zlib-ng/blob/2.3.3/LICENSE.md (e866d7ac18620a2229727e3a0512ab688176cbd8); https://github.com/mm2/Little-CMS/blob/lcms2.19.1/LICENSE (85480b50b0c5860b541dc3b0032084c55ca91dcd).

Pillow 13.0.0 release notes clarify that the FriBiDi shim is MIT-CMU, not LGPL, and that FriBiDi itself is not shipped in official wheels; the official build documentation excludes libimagequant from distributed binaries. The retained wheel SBOM nevertheless lists both upstream libraries. Do not equate SBOM listing with binary inclusion; see https://pillow.readthedocs.io/en/stable/releasenotes/13.0.0.html and https://pillow.readthedocs.io/en/stable/installation/building-from-source.html .

Remaining decisions: preserve all applicable attributions, establish exact source/build completeness for actually shipped copyleft components and native code, confirm applicable platform rights and font/resource notices. The evidence is sufficient to stop repeating the same binary inspections, not to certify legal compliance. No additional automated run required for this review snapshot.
