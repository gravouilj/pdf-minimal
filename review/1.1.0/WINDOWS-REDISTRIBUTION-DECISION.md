# Windows redistribution — decision questions, not a license grant

The exact Windows 1.1.0 candidate contains Microsoft VC runtime and Universal CRT files and CPython-linked executable modules. The founder's local archive check confirms the CPython notice contains the Microsoft Distributable Code conditions.

Microsoft documentation:
- https://learn.microsoft.com/en-us/cpp/windows/redistributing-visual-cpp-files
- https://learn.microsoft.com/en-us/visualstudio/releases/2022/redistribution
- https://learn.microsoft.com/en-us/visualstudio/releases/2026/redistribution
- https://visualstudio.microsoft.com/license-terms/
- https://www.microsoft.com/licensing/guidance/Visual-Studio
- exact CPython conditions: https://github.com/python/cpython/blob/v3.15.2/PC/crtlicense.txt

Microsoft offers Visual Studio Community without charge for eligible individuals and open-source development. That is a possible grant route, not proof that this project's exact copied files and downstream distribution are authorized. Do not buy a license on this evidence alone.

To resolve with qualified counsel or Microsoft licensing support:
1. Identify the exact Visual Studio / Build Tools version and license governing the build and actual redistributable files. Hosted runner access alone is not evidence that the distributor has accepted the relevant terms.
2. Establish the grant for redistribution of both standalone VC/UCRT files and Microsoft code already embedded in CPython/Pillow modules, including whether the CPython downstream conditions supply the required authorization for this distribution.
3. Identify the exact restrictions and acceptance mechanism applicable solely to Microsoft Distributable Code (direct install and WinGet silent install), without imposing additional restrictions on AGPL-covered code. Determine whether the existing notices satisfy any parts of the requirement and whether a separate installer agreement is needed. A checkbox, an AGPL notice, or a public source ZIP alone is not proof.
4. If the present route cannot be established, assess using the official Microsoft runtime installation path or an alternative build/packaging architecture; this requires native dependency analysis because embedded code remains relevant. Do not simply delete DLLs from an existing installer.
5. Apply the result to the already public Windows 1.0.0 distribution; consider temporary suspension of Windows distribution while the grant is unresolved, subject to owner approval and impact review. Do not delete release assets without that approval.

No definitive legal conclusion, agreement acceptance, external message or publication is made by this review.
