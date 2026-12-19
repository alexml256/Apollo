# Apollo v0.2.1 — The Artwork, Grey Themes

Apollo is a local-first document editor built with Rust for Windows x64, Ubuntu 24.04 x86-64, and Chrome, Edge, and Firefox.

- The application icon, the window headers, the browser favicon, and the documentation show the Apollo artwork itself, the white head on its black square. It stays the same in every theme.
- The Light and Dark themes use grey, white, and black. Sepia and Cyberpunk keep their colours.

## Before you upgrade

- Documents, library, settings, and the chosen appearance stay as they are.
- Documents saved by the release before v0.2.0 do not open. Export them as Word or text from that release first.

## Download

Use the Windows setup wizard or portable ZIP, the Ubuntu package or Linux AppImage, or open the offline `Apollo.html` included in the web ZIP. Match your download against `SHA256SUMS.txt`. [Installation](../getting-started/installation.md)

[Engineering checks](release-readiness.md) · [License inventory and notices](../../THIRD-PARTY.md)

# Apollo v0.2.0 — New Name, New Logo

Apollo is a local-first document editor built with Rust for Windows x64, Ubuntu 24.04 x86-64, and Chrome, Edge, and Firefox.

- Apollo is the new name of the project. The desktop app, the browser edition, the packages, and the documentation use the new name and logo.
- Native documents save as `.apollo`. The file layout is unchanged, and Word, PDF, and text files open as before.
- The library, settings, and recovery drafts of an earlier release carry over the first time Apollo starts, on the desktop and in the browser edition.
- Word comments created by Apollo name Apollo as their author.
- Library actions preserve saved document text when another browser tab still shows an earlier revision.
- Conflicting edits reopen as recovery copies. Apollo keeps a draft in memory and prompts you to download it if shared storage cannot be written safely.

## Before you upgrade

- Documents saved in the earlier native format do not open in Apollo. Export them as Word (`.docx`) or plain text from the earlier release first.
- Close the earlier release before you start Apollo.
- The hosted editor has a new address. Its library stays in your browser profile and carries over when you open the new address.

## Download

Use the Windows setup wizard or portable ZIP, the Ubuntu package or Linux AppImage, or open the offline `Apollo.html` included in the web ZIP. Match your download against `SHA256SUMS.txt`. [Installation](../getting-started/installation.md)

The original Word package retains complex structures, and Apollo stops Word export when edits are incompatible with that package. Recovery, layout, and platform limits are documented in the compatibility guide. [Known limitations](../compatibility/known-limitations.md)

[Engineering checks](release-readiness.md) · [Measured Windows performance](performance-report.md) · [License inventory and notices](../../THIRD-PARTY.md)
