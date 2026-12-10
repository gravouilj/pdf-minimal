# PDF Minimal 1.1.0 — consolidated release decision, 2026-12-07

**Status: technical evidence review complete for the present scope; binary release not cleared.** This is an engineering/compliance review snapshot, not an opinion of counsel or a certification. Do not rerun successful checks simply to accumulate evidence.

Candidate: draft 470621686, exact revision d96616976b40a75f04c2abff123efffb7bc3b606. Four unchanged assets and exact hashes are documented in README.md.

## Evidence accepted for this snapshot

| Item | Result |
| --- | --- |
| Exact installer and corresponding-source retention | Four asset digests preserved; run 47563406091 |
| Native functionality / Mac human install | Automated checks passed; founder confirms Mac install and use |
| Source ZIP integrity and supplemental inputs | Both exact source ZIPs checked locally; 20/20 pinned supplemental inputs per platform |
| GNU and MPL sources | Run 47653788510 and repeat 47783984179 passed |
| GNU compatible replacement | Both libintl and libidn individually and simultaneously loaded; unchanged frozen worker compressed synthetic PDF; signed modified bundle started, run 47668955820 |
| Pillow | Exact wheel notices match retained notices; both actual texts inspected, Little CMS present in both |
| Rust | 19 unique flagged crates traced; 18 have root/package notice references, selectors MPL headers and source access identified; two copying.rs false positives corrected |
| Mac native worker | Run 47784442963 and direct artifact inspection: 81 records incl. 14 aliases; OpenSSL 3.5.9 and zlib-ng 2.3.3 confirmed |

## Accompanying documentation

- [Third-party notices supplement](NOTICES-SUPPLEMENT.md), original texts under notices/, [Rust review](RUST-NOTICE-REVIEW.md), [native review](NATIVE-NOTICE-REVIEW.md).
- [Mac recipient replacement guide](MAC-LGPL-REPLACEMENT-GUIDE.md) and tested script at ae7d45e018258edf70077a918cf4a43f329f12e1.
- [Platform rights decision](PLATFORM-RIGHTS-DECISION.md), [Windows question for Microsoft](WINDOWS-LICENSING-QUESTION.md).

## Remaining release gates (not a request to repeat generic tests)

1. Complete recipient-facing attributions (including actual objc2 terms/copyright), exact corresponding-source and native dependency completeness for required components, fonts/resources, and any relevant codec patent issues. The source archives and notice supplements are review evidence, not proof all these obligations are satisfied.
2. Resolve specific SDK-derived-content rights for Mac and CRT/embedded-code redistribution and downstream acceptance for Windows. These need a qualified decision or clarification, not more successful CI runs. No evidence that a commercial Ghostscript license is inherently required or that a paid Apple/Microsoft membership would solve all issues.
3. Before release, arrange durable recipient access to the matching complete source/notice package, approve the final license disposition, and finish candidate-specific interactive/offline validation where still missing (Windows especially). Mac may be considered separately if its gates are resolved; do not publish Windows assets accidentally from the shared draft.

**Decision: keep draft unpublished.** Existing v1.0.0 requires an independent review of similar issues. No changes to its public assets are authorized here. Do not broaden promotion or submit Product Hunt while release readiness is uncertain; recommend reconsidering the December 9 target, with no schedule change made. This closes the current investigation loop rather than representing unresolved issues as resolved.
