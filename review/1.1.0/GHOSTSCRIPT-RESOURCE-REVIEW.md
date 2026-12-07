# Ghostscript 10.08.0 resources and source review — 2026-12-07

Review evidence, not release clearance. Exact candidate d96616976b40a75f04c2abff123efffb7bc3b606.

## License and document output

Artifex distributes Ghostscript under AGPL or commercial licensing. The project's AGPL-3.0-only route does not by itself require a commercial license, provided applicable conditions are met. Preserve all corresponding-source and notice obligations. See https://ghostscript.com/faq/ and https://www.gnu.org/licenses/agpl-3.0.html.

Exact upstream tag ghostpdl-10.08.0 root LICENSE (blob 52e83a2ac365dba3fb6aa5b677625504fa3004ae) was retrieved and preserved verbatim in notices/ghostscript-10.08.0-LICENSE.txt. Source: https://github.com/ArtifexSoftware/ghostpdl/blob/ghostpdl-10.08.0/LICENSE . It identifies AGPL v3 or later for Ghostscript and a specific embedding exception for Resource/Font. The exact upstream Resource/Font directory contains 35 files (C059, NimbusMonoPS, NimbusRoman, NimbusSans, NimbusSansNarrow, P052, URWBookman, URWGothic, D050000L, StandardSymbolsPS, Z003). Embedding these font programs in a document does not impose AGPL on that document. This is not a blanket grant for all system/user/third-party fonts.

Resource/CMap except Identity-UTF16-H is separately licensed by Adobe; the sampled 90ms-RKSJ-H header contains copyright 1990–2015 Adobe Systems Incorporated and BSD-style binary attribution conditions. Preserve exact notices for all included CMaps, not a single sample as a substitute. The upstream Resource/CIDFont directory lists ArtifexBullet. The root LICENSE also flags jpegxr as not AGPL-compatible. The upstream [documentation](https://ghostscript.readthedocs.io/en/gs10.08.0/Readme.html) distinguishes non-free PCL fonts. Presence in the broader GhostPDL source tree does not establish inclusion in the distributed Ghostscript executable. Verify actual build configuration and contents; do not infer absence from filenames or infer infringement from unused source files.

## Exact candidate evidence

Reviewed scripts/stage_runtime.py, scripts/assemble-homebrew-sources.py, scripts/assemble-draft-assets.py and .github/workflows/validate-1.1.0-installers.yml at the exact candidate revision. Mac copies Ghostscript resource trees (Resource, lib, fonts, iccprofiles) and configures Fontconfig to search installed OS and user font paths; no explicit copying of /System/Library/Fonts or /Library/Fonts was found in the staging code. Windows copies the same named resource trees and bin from the official hash-pinned Ghostscript installer. The retained Windows source archive includes the same-version hash-checked ghostpdl source; Mac has 21 formula recipes and 30 source/resource entries confirmed in the earlier local review. Homebrew assembler checks recipe list against actual runtime inventory and preserves hashes and notices. This does not yet prove exact source completeness or exact contents of compiled-in resources.

Original Mac job log https://github.com/gravouilj/pdf-minimal/actions/runs/47563406091/job/145809679066 records the ARM64 Sequoia Ghostscript 10.08.0 Homebrew bottle and install_name_tool from /Applications/Xcode_16.4.app. This establishes Xcode 16.4 tool usage for the relocation step, not the precise SDK version or applicable agreement for all compiled components. Mac and Windows build logs inspected for font/JPEG XR references; no conclusive evidence of JPEG XR inclusion or exclusion. Do not equate absence in log output with absence from executable.

## Remaining specific verification

- Compare exact retained resource names and hashes with corresponding upstream source and actual Homebrew recipes, including compiled-in resources and any extra fonts, CMaps, ICC profiles and notices. Identify JPEG XR/PCL scope from actual build evidence; do not remove files blindly.
- Retain exact corresponding sources and relevant build/relocation scripts with durable equivalent recipient access. Verify recipient notice for embedded CMaps and any other separately licensed resources.
- Review user/system font handling separately from shipped font files. Do not package proprietary OS fonts.
- Keep the independent, non-notarized Mac distribution choice; the Apple SDK-derived content question and Windows CRT grant remain separate gates. No new build, no asset changes and no release publication. The release's attached review supplement is not updated by this branch-only record.
