# Compression assistance (1.2 development)

The user-facing fallback is offered after a successful processing operation that did not reduce size, not on engine errors or when the target is already reached. It does not assert that every preset has been tried or that a document is a scan. Standard and custom no-gain responses expose the measured candidate size, but the original is never overwritten. The UI offers an explicit switch to 96 DPI custom settings with grayscale OFF; users can choose grayscale and 72 DPI, and must explicitly launch a new operation and select the output. Batch advice selects only unchanged inputs that did not already meet a target; previously saved and failed items are not retried. No new dependency, network access, updater or security setting.

Remaining scope for 1.2: distinct scan/JPEG quality workflow; text/OCR retention and readability evaluation; real macOS and Windows installer/UI verification. Do not promise guaranteed reduction or claim detection before implementing it. This branch is not a release and does not change application version metadata or the stable release.

## Result layout and image hint

Single and batch successful compression use one presentation model, shared dialog shell, green check only for all-success, same percentage and before/after sizes, original/output names, localized counts and support controls. Partial batches remain neutral. No-gain advice now detects large direct image resources (>=1 MP and both dimensions >=700 px) on at least half of up to eight sampled pages, without decoding pixels or extracting text; it is a heuristic, not proof of scanning or OCR. Unknown, nested or malformed resources fall back to generic advice. Tests include synthetic image PDF and blank PDF. No new dependency or release.

## JPEG recompression and preview

Optional custom JPEG modes use fixed QFactors and disable compressed-image passthrough. No user-controlled PostScript or arbitrary flags. JPEG mode compares extractable text per page before allowing any save; mismatch or extraction error refuses the operation. This is conservative, not a guarantee of OCR correctness or layout. First-page visual comparison is available after a successful single-file compression; uses the existing local preview operation only on explicit click. Original and compressed PDF remain on device. No comparison for batches yet. Synthetic hidden-text regression exercises real Ghostscript and verifies original bytes.
