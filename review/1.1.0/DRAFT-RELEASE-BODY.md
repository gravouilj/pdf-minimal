> [!WARNING]
> **DRAFT — DO NOT PUBLISH YET.** Technical evidence is consolidated, but distribution rights and completeness of the accompanying source and notice materials are not cleared. See [final review](https://github.com/gravouilj/pdf-minimal/blob/b6591c9351a45a91d5d57da06ff30a6aac50ccb9/review/1.1.0/FINAL-REVIEW.md). Windows Microsoft CRT terms and Mac SDK-derived material require resolution. Both installers remain retained for review; a Mac-only release requires separating the Windows installer and its sources first. Remove this warning and internal distribution instructions only after the applicable gates are resolved. No publication or update notification is authorized by this draft.

# PDF Minimal 1.1.0 — More control over PDF compression

**Free. Open source. Unlimited. Offline PDF processing.**

## What's new

- **Batch compression:** compress multiple PDFs individually in one operation, with a summary of saved, unchanged and failed documents.
- **Target file size:** specify a maximum size per PDF. PDF Minimal tries its existing compression presets and tells you if the target cannot be reached. Exact size is not guaranteed.
- **Custom compression:** choose image resolution (72, 96, 150, 200 or 300 DPI), with optional grayscale conversion.
- **Folder selection:** select a folder and optionally include subfolders. Original documents are preserved.

Merge PDFs, convert images to PDF, export pages to JPEG and remove pages as before. Eleven language variants, no account, ads, subscriptions or document uploads. Voluntary contributions remain optional.

## Mise à jour 1.1.0 — Français

- Compression de plusieurs PDF en une seule opération, avec un bilan des résultats.
- Taille maximale cible par document : plusieurs niveaux de compression sont essayés ; l'application indique si l'objectif ne peut pas être atteint.
- Résolution personnalisée des images (72, 96, 150, 200 ou 300 DPI) et conversion facultative en niveaux de gris.
- Sélection d'un dossier et, au choix, de ses sous-dossiers. Les originaux sont préservés.

Toujours gratuit, libre, sans compte, sans publicité, sans abonnement et sans transfert de documents.

## Downloads / Téléchargements

Use the compatible installer in the Assets section below, not a source ZIP. The distribution reviewer must retain only approved platforms and their matching source and notice material before publication.

- macOS Apple Silicon (ARM64): `PDF-Minimal-1.1.0-macOS-arm64.dmg`
- Windows x64: `PDF-Minimal-1.1.0-Windows-x64.exe`

The Mac application is ad-hoc signed, not Apple-notarized. Windows is not commercially signed. Windows setup may require an internet connection to obtain Microsoft WebView2 if missing; PDF processing is local. Verify the SHA-256 checksum and follow the operating system's documented security procedures. Do not disable system protections.

## Updating from 1.0.0 / Mettre à jour depuis la 1.0.0

Open **Updates / Mises à jour** in PDF Minimal and check for updates. Users who opted in to automatic checks will see compatible stable releases when a check runs (at most once every seven days, while the app is running). The app opens the matching download in your browser only when you choose it. Close PDF Minimal before manually installing the new version. On Mac, replace the previous application with the new one; on Windows, run the compatible installer. No automatic installation or forced update.

## Sources and SHA-256 / Sources et empreintes

PDF Minimal: GNU AGPL-3.0-only. Separate third-party licenses apply. Exact application build: `d96616976b40a75f04c2abff123efffb7bc3b606`. Matching platform source archives and applicable recipient-facing notices must accompany every approved installer.

| File | SHA-256 |
| --- | --- |
| `PDF-Minimal-1.1.0-macOS-arm64.dmg` | `a29f17396815dfb5fa2ace6bf41aa86a8463f4ee863fea1f1ffc8156f72758cd` |
| `PDF-Minimal-1.1.0-macOS-arm64-sources.zip` | `96816fdd51df78b8e50c468cbacaa6058e79683a52d19b97889fe412694d8bd3` |
| `PDF-Minimal-1.1.0-Windows-x64.exe` | `58a3a6edf6004341fdf5841c32be9eb329790c858356f59dcb5e457604128f8c` |
| `PDF-Minimal-1.1.0-Windows-x64-sources.zip` | `580bf88840cc2a7e3e6ebd6439057e00815901125e95f1b14e6ed8a691e5f520` |

Developed by [Enjevenir](https://enjevenir.vercel.app/). [Source repository](https://github.com/gravouilj/pdf-minimal).

**Your PDFs. Your computer. No cloud required.**
