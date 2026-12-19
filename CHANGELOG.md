# Changelog

## v0.2.1

- Show the Apollo artwork itself in the application icon, the window headers, the browser favicon, and the documentation. It no longer changes with the theme.
- Restyle the Light and Dark themes in grey, white, and black. Sepia and Cyberpunk keep their colours.

## v0.2.0

- New name and logo across the desktop app, the browser edition, the packages, and the documentation.
- Save native documents as `.apollo`. Documents saved by earlier releases do not open, so export them as Word or text first.
- Adopt the library, settings, and recovery drafts of an earlier release on first launch, on the desktop and in the browser.
- Name Apollo as the author of Word comments.
- Update serde_json to 1.0.157, closing three published security advisories.

## v0.1.1

- Preserve browser drafts when another tab renames, hides, stars, trashes, or restores a document from a stale library.
- Commit browser recovery revisions under separate keys, preserve conflicting edits as copies, and warn when a draft can only be kept in memory.
- Read v0.1.0 browser recovery records, with separate storage for document content and library details.
- Compare normalized Windows paths when verifying the selected file in the share package.

- Larger library cards with first-page previews and clear format labels.
- English desktop and web interface, installation guides, and synthetic demonstration assets.

## v0.1.0

- Source-backed Word editing with Apollo v6 snapshots and safe DOCX export.
- Basic tables, plain headers and footers, common Rust search and replacement, and PDF viewing.
- Desktop recovery checkpoints and browser backup storage.
- Undo for selection-only text replacements and retryable recovery retirement.
- Windows, Ubuntu, and offline browser packages, plus notices, checksums, and SBOMs.

[Release notes](docs/engineering/release-notes.md) · [Measurements](docs/engineering/performance-report.md)
