# Platform rights — final documented decision questions, 2026-12-07

## Apple

The official Xcode and Apple SDKs Agreement, https://www.apple.com/legal/sla/docs/xcode.pdf, sections 2.2, 2.4 and 2.7 were reviewed. Section 2.4 expressly permits macOS app and library distribution outside the App Store without a separate written agreement, subject to the agreement's terms. This is distinct from redistribution of Apple SDK material itself, which section 2.7 restricts subject to applicable law and separately licensed code. No paid Apple Developer Program membership is inherently required solely for distributing a macOS app outside the App Store. Signing/notarization and Gatekeeper are separate trust concerns.

The exact objc2 upstream common LICENSE.md acknowledges uncertainty about generated SDK-derived bindings. Dynamic linking to system frameworks is not evidence that the SDK is redistributed; the mere presence of generated bindings also is not proof of unlawful copying. Resolve the specific question of applicable Apple SDK terms, actual copied/generated content, original copyright and applicable law with qualified review. Confirm the agreement applicable to the exact build/SDK, not simply the currently displayed web version. No Apple permission or legal opinion has been obtained.

## Microsoft

CPython v3.15.2 PC/crtlicense.txt expressly describes downstream conditions applying to Microsoft Distributable Code only. Microsoft Learn's 2026 redistribution list (https://learn.microsoft.com/en-us/visualstudio/releases/2026/redistribution) makes the grant conditional on a validly licensed applicable product and its terms. The official license directory https://visualstudio.microsoft.com/license-terms/ identifies separate Community, Build Tools and V14 Runtime agreements. It does not by itself establish our exact grant, nor acceptance of downstream protective terms. See WINDOWS-LICENSING-QUESTION.md (not sent). Do not accept any terms on behalf of the maintainer, buy a license, remove DLLs blindly or publish Windows based on this evidence alone. Apply the same assessment to public v1.0.0, and separately decide whether to pause distribution after owner review.

## Decision

Technical evidence collection is concluded for the unchanged candidate. Legal clearance is not asserted. No new workflows are needed unless a specific new question or a changed candidate warrants them.
