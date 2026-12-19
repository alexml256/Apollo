# Apollo release checks

## v0.2.1 acceptance

The release changes the artwork and the two main themes. The document engine, the file formats, and the data paths are those of v0.2.0, and the release passes the same Release candidates gates.

`tools/brand_assets.py` derives the application icon, the favicon, and the header mark from `assets/branding/apollo-logo.png` by resizing it alone. A check confirms that every icon frame equals a Lanczos resize of that file, so no inverted, cropped, or recoloured copy ships.

The published files come from [run 50522479252](https://github.com/alexml256/Apollo/actions/runs/50522479252) on `5718a8c`. Both shipped executables carry the icon frames of the resized artwork and the web build embeds the same two images and no other. The hosted editor serves `Apollo.html` from the web ZIP unchanged, and its recovery suite passes in Chrome, Edge, and Firefox.

## v0.2.0 acceptance

The release renames the project, gives it a new logo, and moves the native format to `.apollo`. It passes the same Release candidates gates as v0.1.1: Windows and Ubuntu native checks, Chrome, Edge, and Firefox browser suites, dependency and license verification, packaging and installation checks, and a source archive and workspace SBOM from the same commit.

The published files come from [run 50515348243](https://github.com/alexml256/Apollo/actions/runs/50515348243) on `67c46d1`. The release checksum file covers all published package files and the SBOM, and the hosted editor serves `Apollo.html` from the web ZIP unchanged. The recovery suite passes against the live site in Chrome, Edge, and Firefox.

A browser regression seeds the library, settings, drafts, and retirement markers of an earlier release under their previous names. It checks that the first launch adopts them, keeps the documents and settings saved by this release, follows revision links to their new keys, removes the previous names, creates nothing where the earlier release never ran, and changes nothing on a later launch. Desktop unit tests cover adopting the previous data folder, and a storage test rejects the previous container identifier and file extension.

[Migration regression](../../tools/test_web_migration.cjs) · [Desktop adoption](../../crates/app/src/recovery_paths.rs) · [Release candidates](https://github.com/alexml256/Apollo/actions/workflows/candidates.yml)

## v0.1.1 acceptance

Use the Release candidates run for the commit that supplies the published files. The workflow runs Windows and Ubuntu native checks, Chrome, Edge, and Firefox browser suites, dependency and license verification, and packaging and installation checks. It builds the source archive and workspace SBOM from the same commit. The release checksum file covers all published package files and the SBOM.

The recovery regression checks that metadata changes leave document text intact, stale edits survive as copies, and a deleted entry stays deleted. [Release candidates](https://github.com/alexml256/Apollo/actions/workflows/candidates.yml) · [Recovery regression](../../tools/test_web_recovery.cjs)

## v0.1.0 evidence

The first open-source release supports local work on Windows x64, Ubuntu 24.04 x86-64, and Chrome, Edge, and Firefox.

| Release criterion | Results and boundaries |
| --- | --- |
| Persistence and recovery | Windows reopens a draft after process termination. Under Linux ENOSPC the preceding revision remained readable, and the next save succeeded after space was restored. Browser tests cover reload, blocked IndexedDB, quota failures, and tab close. |
| DOCX and basic layout | A real Word file retained 32 of 33 pages pixel for pixel after a supported edit. The remaining difference stayed on the edited line. Regressions cover OOXML parts, relationships, grids, hyperlinks, sections, and page text. Apollo and Microsoft Word reopened a new DOCX with a table, header, and footer created in Apollo. |
| PDF | Tests cover text, a scan image, blank pages, navigation, and export. The browser's PDF viewer displays the original in the web client. |
| Shared Rust core | Rust components handle formats, validation, literal Unicode search, text replacement, tables, and header and footer operations. Desktop uses GPUI. Browser input and selection use the DOM. |
| Dependencies | The release audit reported zero known RustSec vulnerabilities. Fifteen specific maintenance warnings were reviewed. New warnings and known vulnerabilities fail the checks. Packages include notices, an SBOM, and applicable MPL sources. |
| Build and delivery | GitHub Actions builds Windows, Linux, Web, and the source archive and checks installation, privacy, and checksums. Two browser builds made in one CI environment must produce identical bytes. |

Later releases cover macOS, Safari, signing, collaboration, extended version history, and further optimisation.

[Packaging workflow](https://github.com/alexml256/Apollo/actions/workflows/candidates.yml) · [Test report](test-report.md) · [Formats](../compatibility/file-formats.md) · [Known limitations](../compatibility/known-limitations.md) · [Security](security-report.md) · [Performance](performance-report.md)
