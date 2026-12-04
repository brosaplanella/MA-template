# Changelog

Changes to the MA-template copier template, newest first. Versions are the git tags that
`uvx copier copy` and `uvx copier update` use. Numbers in brackets are issues or pull requests.

Files a module owns (`_module.yml`, the notes and sheets, `_shared/macros.tex`, ...) are never
changed by `copier update`: **"In your module"** lists what to do by hand.

To add an entry: write it under "Unreleased" in the pull request that makes the change. When
tagging, rename "Unreleased" to the new version and date.

## Unreleased

### Added

- `docs/conventions.md`: the module's conventions (notation, coordinate systems, standards),
  starting with examples to change. Module-owned; `AGENTS.md` tells agents to follow it (#14).
  **In your module:** an update adds the file if you do not have one; edit or replace the
  examples.

## v0.2.0 (2026-12-02)

The v0.1 freeze (#12): fixes and features from the MA302 port.

### Added

- `scripts/rollover.py 2027/28` rolls a module over to a new academic year: tags last year,
  resets release flags and dates, assignment deadlines, the notes address and the change
  lists. The leak check warns about a sheet released before the current academic year
  started (#37, #61).
- `show-release-note: false` (under `defaults:` or per sheet) leaves out the "Solutions
  released" line under the title (#53).
- `import_latex.py --difficulty easy=1,medium=2,hard=3` turns old difficulty macros into
  `[N]{.difficulty}`, in questions, sub-parts and running text (#52).
- `import_latex.py` reports hard-coded references to the notes ("Definition 2.12") with a
  suggested `{{< notes label >}}`, and lists only the package commands the text actually uses
  (#52).
- Handover note for the freeze: `docs/handover.md` (#12).

### Changed

- New modules no longer get `solutions-released: false` under each sheet: a sheet without its
  own value follows `defaults:`, so `solutions-released: true` under `defaults:` now works
  (#57).
- A custom `difficulty-icon` takes the theme accent colour in HTML, also in dark mode (#50).

### Fixed

- An empty `release-date` counts as missing: no more "Solutions released on ." (#53).
- `copier update` no longer re-creates starter content a module deleted (#49).

### In your module

- If you set `solutions-released: true` under `defaults:`, delete the
  `solutions-released: false` lines under the individual sheets in `_module.yml`: they
  override it (the rollover script also removes them).
- Draw a custom difficulty icon in one colour, `accent` (see the `difficulty-icon` comment in a
  new module's `_module.yml`).

## v0.1.5 (2026-12-01)

### Fixed

- `notes_xref.py` numbers subfigures from their parent figure (#47).

## v0.1.4 (2026-11-22)

### Added

- `import_latex.py notes main.tex`: imports LaTeX lecture notes, one chapter per file, with
  theorem-like environments and cross-references (#41).

### Fixed

- An importer bug that could drop text.

### Template development

- The template test also runs on Windows in CI.

## v0.1.3 (2026-11-06)

### Added

- Publishing the notes on GitHub Pages, off by default (#28).

## v0.1.2 (2026-11-06)

### Added

- `scripts/import_latex.py`: imports LaTeX problem sheets and assignments (#25).

## v0.1.1 (2026-11-06)

### Changed

- README: a checklist for setting up a new module (#6); the GitHub step is optional (but
  recommended as a backup).
- TikZ figures on macOS and Linux need MuPDF, not Ghostscript (#8).

### Template development

- The template test runs on Ubuntu and macOS in CI (#8); Dependabot updates the Actions
  versions.

## v0.1.0 (2026-11-05)

First release as a copier template (#7): `uvx copier copy` asks a few questions and creates a
module with lecture notes (book), problem sheets and assignments, each rendered to PDF and HTML.

- Shared style layer, student and staff builds, and a leak check for unreleased solutions.
- Brand palette from one file; Python figure helpers, TikZ figures and code cells.
- Cross-references from the sheets to the notes (`{{< notes label >}}`).
- Template and module maths macros; changes appendix in the notes and change notes on sheets.
- Template-owned files marked as such.
