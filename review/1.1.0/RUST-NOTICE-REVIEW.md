# Candidate Rust notice provenance — reviewed 2026-12-07

Run [47783737337](https://github.com/gravouilj/pdf-minimal/actions/runs/47783737337) recovered exact revision root/package notice candidates for 15 of 16 Mac and 5 of 6 Windows original gaps. The artifact 16044071012 holds the per-crate provenance and exact extracted package notices. Six distinct root texts are retained here to avoid depending solely on an expiring Actions artifact. These are review materials, not a claim that every notice or compiled dependency has been cleared.

## One remaining standalone notice gap: selectors 0.41.0

The retained crate SHA-256 `8322aebea94a6cc288ff884e8a49bdbceef60206c400c6c46d22e62fc4fd91a6` was verified in run 47653788510 and is in both source bundles. The exact upstream revision 34d25f741765a0bdb894f8271852e633299352d8, [selectors/Cargo.toml](https://github.com/servo/stylo/blob/34d25f741765a0bdb894f8271852e633299352d8/selectors/Cargo.toml), declares MPL-2.0 and authors The Servo Project Developers. The exact [selectors/lib.rs](https://github.com/servo/stylo/blob/34d25f741765a0bdb894f8271852e633299352d8/selectors/lib.rs) (blob e60fe5be257f03091569b56a149e7c95ab186bfb) contains the MPL Exhibit A notice pointing to https://mozilla.org/MPL/2.0/. MPL section 3 and Mozilla's FAQ (https://www.mozilla.org/en-US/MPL/2.0/FAQ/) allow appropriate source headers/license references; lack of a separate LICENSE file is not in itself a violation. Preserve the exact source and its headers and provide recipient source access as documented in LOCAL-ARCHIVE-FINDINGS.md. This sample header is confirmed; no blanket claim that every file has been reviewed.

## Exact root text provenance

| Retained file under notices/rust | Source | Git blob |
| --- | --- | --- |
| alloc-stdlib-0.3.0-BSD-3-Clause.txt | https://github.com/dropbox/rust-alloc-no-stdlib/blob/0a81fd6928ea3b33c8cd484aa4575d50ffb98012/LICENSE | `cd496ba72eb37e83a44958358d1f89a8a28cbc15` |
| objc2-common-upstream-LICENSE.md | https://github.com/madsmtm/objc2/blob/7b1abfd750a2cacaea71d6a56ecfb83cb7de560b/LICENSE.md | `540ae4c81adb5f64a9f61e222b688880da24300e` |
| tauri-plugin-2.8.0-APACHE-2.0.txt | https://github.com/tauri-apps/tauri/blob/9379ff12ec0d87b969bb3e845acc5e34f19f5b31/LICENSE-APACHE-2.0 | `f433b1a53f5b830a205fd2df78e2b34974656c7b` |
| tauri-plugin-2.8.0-MIT.txt | https://github.com/tauri-apps/tauri/blob/9379ff12ec0d87b969bb3e845acc5e34f19f5b31/LICENSE-MIT | `b08530d59433b3060f4fad8751ac2610c0b0aff3` |
| tauri-plugin-2.8.0-LICENSE.spdx | https://github.com/tauri-apps/tauri/blob/9379ff12ec0d87b969bb3e845acc5e34f19f5b31/LICENSE.spdx | `4080281f12fc44a831babb7bb4f531aeb070078b` |
| webview2-rs-MIT.txt | https://github.com/wravery/webview2-rs/blob/edc2caf886175ccaebe86078c9cfe1ae2a187328/LICENSE | `de9a7e660e173136b351982a34f715af424ff812` |

All five objc2 revisions recorded by the collector have the same LICENSE.md blob (540ae4c81adb5f64a9f61e222b688880da24300e). The two webview2-rs revisions have the same MIT license blob (de9a7e660e173136b351982a34f715af424ff812). The upstream objc2 LICENSE.md distinguishes MIT-only crates from Zlib/Apache/MIT alternatives and explicitly notes uncertainty regarding Apple SDK-derived material. It is not a full set of copyright attributions. Preserve the package-specific notices (including objc2-foundation's two collected notices) and review full applicable MIT/copyright texts and Apple SDK terms; do not treat this caveat as proof of infringement. The webview2-rs wrapper MIT license is separate from the Microsoft runtime's terms.

## Distribution decisions

The original 19 unique separate-file gaps now have upstream license references or recovered root/package notices. No need to search for a nonexistent standalone selectors license again. Before release, assemble an accompanying durable notices supplement with the original archive notices, actual copyright texts and the verified source-access references. The artifact is evidence, not the public source offer. Other native components and Microsoft redistribution remain open. No installer changes.

## Correction after reading actual artifacts

The two files originally counted as separate objc2-foundation notices are src/copying.rs and src/tests/copying.rs, implementing/testing NSCopying. They are source code, not license texts. This was a false positive of the filename-based collector. The common objc2 LICENSE.md was genuinely recovered at the exact revisions; it states licensing alternatives and Apple SDK caveat, but does not itself reproduce all applicable copyright and MIT terms. Do not count those two source files as notices. All 19 unique flagged crates have an identified upstream licensing route; full attribution and platform-specific rights still require resolution.
