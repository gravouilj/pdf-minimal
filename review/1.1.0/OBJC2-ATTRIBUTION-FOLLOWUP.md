# objc2 attribution follow-up — 2026-12-07

Review only; no release clearance. Exact candidate d96616976b40a75f04c2abff123efffb7bc3b606.

The upstream maintainer directed the notice question in [issue 23](https://github.com/madsmtm/objc2/issues/23#issuecomment-6436745865) to [issue 826](https://github.com/madsmtm/objc2/issues/826). The maintainer confirmed the earlier crate licenses are as declared in their license fields ([reply](https://github.com/madsmtm/objc2/issues/826#issuecomment-6103078978)), but did not confirm completeness of copyright attribution ([reply](https://github.com/madsmtm/objc2/issues/826#issuecomment-6107377999)). The MIT-only group in the exact common license remains objc2, block2, objc2-foundation and objc2-encode. Do not select Apache or Zlib for that group. The open relicensing proposal is not a grant. Candidate Cargo.lock includes objc2 0.6.5, not 0.6.4.

## Retained verbatim upstream texts

| Local file under notices/rust | Source | Git blob |
| --- | --- | --- |
| objc2-later-LICENSE-MIT.txt | https://github.com/madsmtm/objc2/blob/ee9a7ada2131f5944b8750428e265c15632f2a19/LICENSE-MIT.txt | ce8c4c17fd88f6cf5f3720c08fa685434e3cbcbb |
| objc2-later-LICENSE-APACHE.txt | https://github.com/madsmtm/objc2/blob/ee9a7ada2131f5944b8750428e265c15632f2a19/LICENSE-APACHE.txt | 367635181689ec6e1efadf43eaa48503acaf34a8 |
| objc2-later-LICENSE-ZLIB.txt | https://github.com/madsmtm/objc2/blob/ee9a7ada2131f5944b8750428e265c15632f2a19/LICENSE-ZLIB.txt | e53b4121d96c9c337cc7fee57c0177e4a63b1da0 |
| rust-objc-historical-LICENSE.txt | https://github.com/SSheldon/rust-objc/blob/master/LICENSE.txt | e9ab3babc0d8602b83dccde8a462f8f3dc1e52ad |

The first three texts were added at the recorded upstream revision after the candidate crate source revisions. They are supplemental evidence, not proof of retroactive licensing changes or full attribution. The historical rust-objc MIT notice names Steven Sheldon; retain it as historical provenance, not as evidence it covers every downstream crate or contributor. The later root MIT text names Mads Marquart. No fabricated copyright holder or blanket assertion of completeness. The checked roots of rust-objc-foundation, rust-objc-id and rust-objc-exception did not expose a standalone LICENSE file; source-level provenance remains to be reviewed.

## Apple question for qualified review (not sent)

For this exact build, which generated binding material in objc2 is copied from Apple SDK headers, rather than independently expressed interface descriptions? Does the applicable SDK agreement or separately licensed material permit the resulting distribution of (a) compiled code linked to system frameworks and (b) any generated binding sources distributed in matching source archives? Can the exact build SDK and agreement be identified, and which original attribution notices must be retained? Distinguish ordinary macOS application distribution from redistribution of SDK material. No Apple approval or legal opinion has been obtained.

## Decision

Add these texts to the working review only. Before distribution reconcile them with original source notices, exact source archive coverage, and applicable platform rights. Do not publish, modify the installers or treat the attached review ZIP as updated. Windows CRT rights and interactive/offline validation remain open. No new build or generic rerun.
