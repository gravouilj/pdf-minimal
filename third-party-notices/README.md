# Supplemental third-party notices — 1.0.0 candidate

These are accompanying review materials for the two exact draft binaries recorded in [the source map](../SOURCES-1.0.0.md). They supplement the source archives already retained in draft v1.0.0; they do not modify those binaries or certify legal compliance.

Both review reports recorded zero missing Python source distributions. The separate-notice collector flagged 16 Rust and 2 npm packages on macOS and 6 Rust and 2 npm packages on Windows: 19 distinct Rust packages and 4 distinct npm build packages after deduplication. A missing separate notice file is not proof of a missing license. Preserve the existing source archives and their hashes.

## Recovered upstream notice texts and provenance

- [alloc-stdlib-BSD-3-Clause.txt](alloc-stdlib-BSD-3-Clause.txt) — [upstream text](https://github.com/dropbox/rust-alloc-no-stdlib/blob/0a81fd6928ea3b33c8cd484aa4575d50ffb98012/LICENSE), Git blob `cd496ba72eb37e83a44958358d1f89a8a28cbc15`. Repository snapshot declares alloc-stdlib 0.3.0; exact crate VCS revision not independently established.
- [objc2-upstream-license-policy.md](objc2-upstream-license-policy.md) — [upstream text](https://github.com/madsmtm/objc2/blob/frameworks-0.3.2/LICENSE.md), Git blob `540ae4c81adb5f64a9f61e222b688880da24300e`. Same license-policy blob verified in tags objc2-0.6.5, block2-0.6.2, dispatch2-0.3.1, objc2-encode-4.1.0 and frameworks-0.3.2; policy refers to SPDX terms and discusses Apple SDK-derived bindings.
- [tauri-plugin-2.8.0-MIT.txt](tauri-plugin-2.8.0-MIT.txt) — [upstream text](https://github.com/tauri-apps/tauri/blob/tauri-plugin-v2.8.0/LICENSE-MIT), Git blob `b08530d59433b3060f4fad8751ac2610c0b0aff3`. Exact version tag, workspace notice.
- [tauri-plugin-2.8.0-Apache-2.0.txt](tauri-plugin-2.8.0-Apache-2.0.txt) — [upstream text](https://github.com/tauri-apps/tauri/blob/tauri-plugin-v2.8.0/LICENSE-APACHE-2.0), Git blob `f433b1a53f5b830a205fd2df78e2b34974656c7b`. Exact version tag, workspace notice.
- [webview2-rs-MIT.txt](webview2-rs-MIT.txt) — [upstream text](https://github.com/wravery/webview2-rs/blob/edc2caf886175ccaebe86078c9cfe1ae2a187328/LICENSE), Git blob `de9a7e660e173136b351982a34f715af424ff812`. Pinned repository snapshot declares webview2-com/sys 0.39.1 and macros 0.8.1; exact crate VCS revision not independently established.
- [MPL-2.0.txt](MPL-2.0.txt) — [upstream text](https://github.com/servo/servo/blob/34fde6787bc7a102dce922e9691a2674d29018f2/LICENSE), Git blob `d8b475b6e17e390d702c9be4d3a735c7622b9735`. Full MPL 2.0 license text; selectors 0.41.0 is MPL-2.0 according to its published Cargo manifest. This copy is a license text, not evidence that the Servo tree is the exact selectors source.
- [Leptonica 1.87.0](leptonica-1.87.0.txt) — previously preserved upstream notice from the exact version tag.

The objc2 project's shared policy identifies MIT for objc2, block2, objc2-foundation and objc2-encode, and Zlib OR Apache-2.0 OR MIT for other crates. Use the actual per-crate Cargo metadata and source headers; the policy itself is not a standalone copy of every license. The upstream policy also explicitly identifies uncertainty around Apple SDK-derived bindings. Do not treat this policy as a blanket redistribution approval. License texts: [MIT](https://opensource.org/license/mit), [Zlib](https://opensource.org/license/zlib), [Apache-2.0](tauri-plugin-2.8.0-Apache-2.0.txt), [MPL-2.0](MPL-2.0.txt).

## Exact Rust source packages

The following archive URLs are derived from the exact package names and versions in the two build commits' Cargo.lock. SHA-256 values are the recorded registry checksums, **not independently downloaded and rehashed here**. Recipients can retrieve the exact upstream package sources and preserve original source headers and any notices. Confirm source access and complete accompanying notices; for MPL-2.0 covered files, make the source available under MPL-2.0 and preserve notices.

| Package | Platform | Exact source archive | Cargo.lock SHA-256 |
| --- | --- | --- | --- |
| alloc-stdlib 0.3.0 | Mac + Windows | [crate](https://static.crates.io/crates/alloc-stdlib/alloc-stdlib-0.3.0.crate) | `0b5c1865780388bfa186411ab5f247819487fc4864c6e9c3106611fa347586e1` |
| block2 0.6.2 | Mac | [crate](https://static.crates.io/crates/block2/block2-0.6.2.crate) | `cdeb9d870516001442e364c5220d3574d2da8dc765554b4a617230d33fa58ef5` |
| dispatch2 0.3.1 | Mac | [crate](https://static.crates.io/crates/dispatch2/dispatch2-0.3.1.crate) | `1e0e367e4e7da84520dedcac1901e4da967309406d1e51017ae1abfb97adbd38` |
| objc2 0.6.5 | Mac | [crate](https://static.crates.io/crates/objc2/objc2-0.6.5.crate) | `08849bbd4767dfae9457696856ae1c84fe4e0281bbe4a7abff2d0e06fb7981f8` |
| objc2-app-kit 0.3.2 | Mac | [crate](https://static.crates.io/crates/objc2-app-kit/objc2-app-kit-0.3.2.crate) | `d49e936b501e5c5bf01fda3a9452ff86dc3ea98ad5f283e1455153142d97518c` |
| objc2-core-foundation 0.3.2 | Mac | [crate](https://static.crates.io/crates/objc2-core-foundation/objc2-core-foundation-0.3.2.crate) | `2a180dd8642fa45cdb7dd721cd4c11b1cadd4929ce112ebd8b9f5803cc79d536` |
| objc2-core-graphics 0.3.2 | Mac | [crate](https://static.crates.io/crates/objc2-core-graphics/objc2-core-graphics-0.3.2.crate) | `e022c9d066895efa1345f8e33e584b9f958da2fd4cd116792e15e07e4720a807` |
| objc2-encode 4.1.0 | Mac | [crate](https://static.crates.io/crates/objc2-encode/objc2-encode-4.1.0.crate) | `ef25abbcd74fb2609453eb695bd2f860d389e457f67dc17cafc8b8cbc89d0c33` |
| objc2-exception-helper 0.1.1 | Mac | [crate](https://static.crates.io/crates/objc2-exception-helper/objc2-exception-helper-0.1.1.crate) | `c7a1c5fbb72d7735b076bb47b578523aedc40f3c439bea6dfd595c089d79d98a` |
| objc2-foundation 0.3.2 | Mac | [crate](https://static.crates.io/crates/objc2-foundation/objc2-foundation-0.3.2.crate) | `e3e0adef53c21f888deb4fa59fc59f7eb17404926ee8a6f59f5df0fd7f9f3272` |
| objc2-io-surface 0.3.2 | Mac | [crate](https://static.crates.io/crates/objc2-io-surface/objc2-io-surface-0.3.2.crate) | `180788110936d59bab6bd83b6060ffdfffb3b922ba1396b312ae795e1de9d81d` |
| objc2-quartz-core 0.3.2 | Mac | [crate](https://static.crates.io/crates/objc2-quartz-core/objc2-quartz-core-0.3.2.crate) | `96c1358452b371bf9f104e21ec536d37a650eb10f7ee379fff67d2e08d537f1f` |
| objc2-uniform-type-identifiers 0.3.2 | Mac | [crate](https://static.crates.io/crates/objc2-uniform-type-identifiers/objc2-uniform-type-identifiers-0.3.2.crate) | `7902ac02859fc1f7045f8b598c63f1ae0cc7efeaa06a9bc9f3d9a3c955974fa4` |
| objc2-web-kit 0.3.2 | Mac | [crate](https://static.crates.io/crates/objc2-web-kit/objc2-web-kit-0.3.2.crate) | `b2e5aaab980c433cf470df9d7af96a7b46a9d892d521a2cbbb2f8a4c16751e7f` |
| selectors 0.41.0 | Mac + Windows | [crate](https://static.crates.io/crates/selectors/selectors-0.41.0.crate) | `8322aebea94a6cc288ff884e8a49bdbceef60206c400c6c46d22e62fc4fd91a6` |
| tauri-plugin 2.8.0 | Mac + Windows | [crate](https://static.crates.io/crates/tauri-plugin/tauri-plugin-2.8.0.crate) | `7ace389bb5d5ac6379af1e50981a7860e254157c8d333627473a2c9d23134047` |
| webview2-com 0.39.1 | Windows | [crate](https://static.crates.io/crates/webview2-com/webview2-com-0.39.1.crate) | `3f89fca7a704cee10dcb3654c1dbb8941d1783132f1917358af75bec37a7d7e6` |
| webview2-com-macros 0.8.1 | Windows | [crate](https://static.crates.io/crates/webview2-com-macros/webview2-com-macros-0.8.1.crate) | `67a921c1b6914c367b2b823cd4cde6f96beec77d30a939c8199bb377cf9b9b54` |
| webview2-com-sys 0.39.1 | Windows | [crate](https://static.crates.io/crates/webview2-com-sys/webview2-com-sys-0.39.1.crate) | `b3a07132775117d6065853d9d1178157b8c90e228de47129d6bce2c7edebedfb` |

## npm native build packages

All four entries are marked dev:true and optional:true in both actual build lockfiles. They are platform-specific build tool binaries, not ordinary application runtime dependencies. The Vite dist output and Tauri installer package the application and its runtime resources, not the node_modules directory. This is a build-scope assessment, not an inspection of every byte of the compiled frontend. Their license declarations and exact locked artifact references are retained for transparency; do not redistribute their native binaries as part of this supplement.

| Package | Version | License in lock | Exact registry artifact |
| --- | --- | --- | --- |
| @rolldown/binding-darwin-arm64 | 1.3.4 | MIT | [tarball](https://registry.npmjs.org/@rolldown/binding-darwin-arm64/-/binding-darwin-arm64-1.3.4.tgz) |
| @rolldown/binding-win32-x64-msvc | 1.3.4 | MIT | [tarball](https://registry.npmjs.org/@rolldown/binding-win32-x64-msvc/-/binding-win32-x64-msvc-1.3.4.tgz) |
| @tauri-apps/cli-darwin-arm64 | 2.13.0 | Apache-2.0 OR MIT | [tarball](https://registry.npmjs.org/@tauri-apps/cli-darwin-arm64/-/cli-darwin-arm64-2.13.0.tgz) |
| @tauri-apps/cli-win32-x64-msvc | 2.13.0 | Apache-2.0 OR MIT | [tarball](https://registry.npmjs.org/@tauri-apps/cli-win32-x64-msvc/-/cli-win32-x64-msvc-2.13.0.tgz) |

## Remaining publication decision

- Verify the notice and corresponding-source obligations of the actual linked and frozen components, including Pillow and CPython bundled native libraries, any LGPL replacement/relinking requirements, Ghostscript build inputs/fonts, and applicable platform SDK and runtime terms. These materials do not resolve all of those questions.
- Review current dependency security advisories. This supplement does not assert that every dependency is vulnerability-free.
- Test the **retained draft installers**, not another build, on independent supported systems. Document unsigned/notarization limitations and Windows setup's possible WebView2 download. Verify actual offline use, UI launch and all four tool groups.
- Supply all necessary source/notice materials with equivalent, durable access when the release is approved. Do not publish the two draft-only review JSON assets. See [distribution policy](../DISTRIBUTION.md) and [release process](../RELEASE-PROCESS.md).

No additional binary build is necessary merely to supply accompanying notices or test the retained installers.
