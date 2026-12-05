# Maintenance

- Enable Dependency graph, Dependabot alerts and security updates in repository settings where available. Enable private vulnerability reporting when supported. Review notifications for pull requests and security alerts.
- Weekly Dependabot checks npm, Cargo, pip and GitHub Actions. Keep package-lock.json and src-tauri/Cargo.lock current; record exact Python versions and hashes for each distributed build.
- Separately review Ghostscript releases and security notices (https://github.com/ArtifexSoftware/ghostpdl-downloads/releases and https://www.ghostscript.com/), native dependencies included in packaging, and OS/WebView security advisories. Ghostscript is not automatically monitored by Dependabot in this project.
- For a proposed update: inspect changes and licenses, run engine tests, build platform candidates, test installation and four tools offline, record results. No automatic merging or release.
- For security fixes, prioritize according to severity and exposure to untrusted PDF files. Notify users after a tested release; the optional in-app update check is implemented and requires a real public release test.
- Keep release binaries and matching sources, notices, build instructions and SHA-256 files together. No public binary release until compliance and clean-machine tests are complete.
