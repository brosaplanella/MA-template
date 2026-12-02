# Handover note: v0.1 freeze

Written 2 December 2026 for issue #12. The author is away from 15 December to 8 January.
During that time the template is frozen: tiny fixes only, no new features. This note is for
anyone maintaining or using the template meanwhile, and for the author on return.

## State at the time of writing

- Latest tag: `v0.1.5` (1 December). `main` has five merged pull requests on top of it
  (#51, #54, #55, #56, #58), not yet tagged. Choosing the next tag (and whether it
  is the frozen v0.1) is the author's decision.
- No pull requests are open. One is expected for #37 (yearly rollover script); see below.
- MA302 has been ported onto the template (#11, closed 2 December), in its own private
  repository. It is the only real module on the template so far.

## What changed in v0.1.x

| Tag | Date | Changes |
|-----|------|---------|
| `v0.1.0` | 5 Nov | First release: copier wizard (#7). Tutorial content moved to the separate manual repository (tag `pre-split`, #30). |
| `v0.1.1` | 6 Nov | README checklist for a new module (#6); TikZ on macOS/Linux uses MuPDF instead of Ghostscript; CI tests the template on Ubuntu and macOS (#8); Dependabot for Actions. |
| `v0.1.2` | 6 Nov | LaTeX import of problem sheets and assignments, `scripts/import_latex.py` (#25). |
| `v0.1.3` | 6 Nov | Optional workflow to publish the notes on GitHub Pages, off by default (#28). |
| `v0.1.4` | 22 Nov | LaTeX import of lecture notes (#41); CI also on Windows. |
| `v0.1.5` | 1 Dec | `notes_xref.py` numbers subfigures from their parent instead of crashing (#47). |

Merged on `main` since `v0.1.5` (untagged), mostly follow-ups from the MA302 port:

- #51: `copier update` no longer re-creates starter content a module has deleted (#49).
- #54: a custom difficulty icon follows the theme colour, so it is readable in dark mode (#50).
- #55: `show-release-note: false` hides the "Solutions released" line; an empty
  `release-date` is treated as missing (#53). README describes the "upload all hidden,
  unhide when due" Moodle routine.
- #56: `import_latex.py` turns difficulty macros into `[N]{.difficulty}` (`--difficulty`),
  reports only the package commands the text uses, and reports references by number (#52).
- #58: the wizard no longer writes `solutions-released: false` under each sheet in
  `_module.yml`, so `defaults:` applies (#57).

## How to check it

In this repository (needs Quarto, TinyTeX and uv):

```
uv run scripts/test_template.py            # all answer sets, several minutes
uv run scripts/test_template.py small      # one set
```

This generates modules into `_scratch/test-template/<set>/` from the working copy, imports a
LaTeX sheet and notes, builds the student and staff versions, and checks that a planted leak
makes the leak check fail. The same test runs on GitHub (Ubuntu, macOS, Windows) for pull
requests that touch the template, and by hand from Actions > Test template > Run workflow.

A new module from the latest tag, and its builds:

```
uvx copier copy gh:brosaplanella/MA-template MA999
cd MA999
uv sync
uv run scripts/build.py                    # student build, leak check, _build/upload
uv run scripts/build.py staff              # staff build (files marked -STAFF)
uv run scripts/leak_check.py               # leak check on its own
```

Updating an existing module (commit its work first):

```
uvx copier update --defaults
git diff
uv sync
uv run scripts/build.py
uv run scripts/build.py staff
```

## Uncertain

- **Untagged changes.** `uvx copier copy` and `copier update` use the latest tag, so new and
  updated modules do not get the changes listed above for `main` until it is tagged.
- **`copier update` testing.** `test_template.py` tests `copier copy` only. #13 (update
  existing modules) is still open and asks for a real update between two versions,
  conflicts included, to be tested. Whether this has been done by hand (for example on
  MA302) is not recorded in the repository.
- **Older modules and `solutions-released: false`.** Modules created before #58 (MA302)
  still have `solutions-released: false` under each sheet, and `_module.yml` is never
  touched by updates. The README advice in "Releasing solutions" to delete those lines covers
  this; it now matters only for older modules.
- **#37 before the freeze?** The rollover script is in the "v0.1 freeze" milestone, and its
  pull request was not open at the time of writing. If it does not merge before 15 December,
  it waits until January.
- **README out of date on CI.** The top-level README says Windows is tested locally, but the
  workflow now also runs on Windows.
- Questions still open from the brief or the decisions log: `static/` folder for final
  student PDFs (#17), and whether general editor conventions are personal or departmental
  (#14).

## What comes next

Before the freeze (milestone "v0.1 freeze"):

- #37: yearly rollover script (`scripts/rollover.py`) and a leak-check warning for sheets
  released before the current academic year.
- #12: tag the frozen version once the pull requests for the freeze have merged.

After the author returns (milestone "Later", or no milestone):

- #13: test and document `copier update` between real versions.
- #15: port MA147 onto the template (pure migration first).
- #14: editor agents (conventions and reviewers), in a separate plugin repository.
- #16: parked ideas from the brief (Quarto extension, widgets, devcontainer, accessibility
  and link checks, question bank, licence guidance).
- #17: decide on a `static/` folder; #19: fix a stale sentence in the placeholder chapter 3.

While the author is away: only tiny fixes, each in its own pull request with
`test_template.py` passing. Tags remain the author's decision.
