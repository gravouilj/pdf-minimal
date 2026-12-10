# Draft question for Microsoft licensing support — not sent

Subject: Redistribution of Microsoft VC/UCRT components in a free AGPL-licensed Windows application

We maintain PDF Minimal, a free, open-source AGPL-3.0-only desktop application (https://github.com/gravouilj/pdf-minimal). The Windows x64 installer is built on GitHub Actions and packages a PyInstaller-frozen CPython 3.15.2 worker, Pillow 13.0.0, Ghostscript and a Tauri frontend. The worker contains VCRUNTIME140.dll, VCRUNTIME140_1.dll, ucrtbase.dll, api-ms-win-* DLLs and Python extension binaries. The official CPython license includes PC/crtlicense.txt conditions on Microsoft Distributable Code. Our app does not charge users or restrict modification of AGPL-covered code. We wish to comply with all applicable redistribution terms.

Could you clarify:

1. For a small open-source project using GitHub-hosted Windows build runners and official CPython/Pillow binaries, what exact Microsoft license or downstream grant authorizes redistribution of the copied standalone VC/UCRT files and any linked-in Microsoft code? Would an applicable Visual Studio Community license suffice, or is another grant required for files originating in CPython/Pillow?
2. What exact protective terms and acceptance mechanism are required for downstream users and redistributors of the Microsoft code only, including a direct NSIS installer and silent WinGet installation? Is the CPython notice sufficient for any part, and can acceptance occur via separate terms without adding restrictions to the AGPL-covered application?
3. Would deploying the official Microsoft redistributable separately from our installer address the standalone runtime issue, and what obligations would remain for linked-in code?

We would appreciate a reference to the applicable authoritative license text and redistribution list. We are not requesting a proprietary license for our own application. Thank you.

Internal note: Microsoft licensing guidance distinguishes eligibility for free Community use from redistribution authorization. See https://learn.microsoft.com/en-us/visualstudio/releases/2026/redistribution and https://www.microsoft.com/licensing/guidance/Visual-Studio . No agreement acceptance or external submission has been made.
