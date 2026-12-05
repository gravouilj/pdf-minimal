# WinGet — preparation only, not submitted

Proposed stable ID: `Enjevenir.PDFMinimal`. Moniker: `pdfminimal`. The three manifests are under `manifests/e/Enjevenir/PDFMinimal/1.0.0/`. Copy only that package/version directory to the official community repository's matching location once approved. Do not copy this README or other project files into the Microsoft PR.

The public 1.0.0 Windows installer URL and SHA-256 were verified against GitHub release metadata on 2026-12-05. The v1.0.0 Tauri configuration specifies NSIS currentUser and the online WebView2 bootstrapper. Microsoft's current PR template requests schema 1.28.0. These are draft manifests; publisher metadata in installed Apps & Features has not yet been verified. In particular Tauri has no explicit bundle publisher in the tagged config. Check the actual installer, then adjust Publisher/AppsAndFeaturesEntries to match observed registry values; do not guess a ProductCode.

## Before external submission

- [ ] Resolve the Microsoft Distributable Code redistribution conditions and other third-party obligations in RELEASE-AUDIT.md.
- [ ] Confirm the installed DisplayName, Publisher, DisplayVersion, scope and uninstall registry entry against the exact published EXE.
- [ ] Validate with `winget validate --manifest ".\manifests\e\Enjevenir\PDFMinimal\1.0.0"` from this directory on Windows with a client supporting schema 1.28.0.
- [ ] On a controlled test Windows machine, test local manifest installation, silent setup, offline PDF tools and uninstall. If required enable local manifests with `winget settings --enable LocalManifestFiles` in an elevated shell; use the ordinary user context for a per-user install. Do not weaken system security or bypass hash validation.
- [ ] Verify missing WebView2 behavior and review installer trust/security.
- [ ] Check for duplicate package/PR and sign the Microsoft CLA personally if required.
- [ ] Create or connect the fork of microsoft/winget-pkgs and submit only the three manifest files after the above checks.

## Future stable releases

Keep the same package ID; use a new version directory, exact public version-specific URL and matching SHA-256 for each released installer. Do not reference the unpublished 1.1.0 draft or automatically submit before review.

After Microsoft acceptance:
```powershell
winget install --id Enjevenir.PDFMinimal --exact
winget upgrade --id Enjevenir.PDFMinimal --exact
```

Submission title: New package: Enjevenir.PDFMinimal version 1.0.0

References:
- https://learn.microsoft.com/windows/package-manager/package/manifest
- https://learn.microsoft.com/windows/package-manager/package/repository
- https://github.com/microsoft/winget-pkgs/blob/master/.github/PULL_REQUEST_TEMPLATE.md

No external Microsoft submission has been made. Framalibre, AlternativeTo and MacUpdate are reported by the project owner as submitted, awaiting validation.
