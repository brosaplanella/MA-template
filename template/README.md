# Module materials (Quarto)

The **lecture notes**, **problem sheets** and **assignments** of this module, each produced as
**PDF and HTML** from one source, with one shared style. Assignment solutions live in the same
repository but never reach students by accident. This repository was created from the
[module template](https://github.com/brosaplanella/MA-template); see "Template updates" below.

> **Keep this repository private.** It holds assignment solutions. Git history is forever: a
> solution that was ever committed stays in the history even after you delete the file.

## What you need (once)

| Tool | Why | Install |
|---|---|---|
| [Quarto](https://quarto.org/docs/get-started/) | builds everything | installer from the website |
| A TeX distribution | PDF output | `quarto install tinytex`, or TeX Live / MiKTeX |
| [uv](https://docs.astral.sh/uv/) | Python: build scripts, code cells, figure helpers | see the uv website |

Then, once, in the repository folder: `uv sync`. This installs everything the build and the
code cells need (numpy, matplotlib, Jupyter, ...) into a project environment (`.venv/`).
On macOS/Linux, TikZ figures also need MuPDF's tools (`brew install mupdf-tools`, or
`sudo apt install mupdf-tools`) to turn them into SVG; TeX Live on Windows needs nothing extra.

Everything works on Windows, macOS and Linux.

### Where to keep this folder (OneDrive users)

Keep the repository **outside** OneDrive/SharePoint-synced folders (for example `C:\dev\MA302`).
Syncing clashes with Quarto's temporary files and with git. GitHub (private) is the backup:
commit and push at the end of every working session.

Material that is not Quarto (exams, scans, handwritten notes, slides) stays in your OneDrive
module folder, for example:

```
OneDrive/.../MA302/
  exams/        never in this repository
  slides/
  ...
C:/dev/MA302/   this repository (notes, problem sheets, assignments)
```

## Setting up a new module

The setup wizard filled in the module code, title, term and lecturer, and created stub notes
and sheets. Then, once:

1. **Build**: `uv sync`, then `uv run scripts/build.py`. It should end with "Leak check passed".
2. [Optional, but recommended to back the module up] **GitHub**: create a **private** repository (empty: no README or licence), then
   ```
   git init -b main
   git add -A
   git commit -m "Create the module from the template"
   git remote add origin git@github.com:<you>/<repository>.git
   git push -u origin main
   ```
   From then on, a GitHub check fails loudly if the repository is ever made public.
3. **`_module.yml`**: set each assignment's `deadline` (they start as `TBC`), and check the
   submission and instructions text under `assignments: defaults:`. Optional: your own
   `difficulty-icon` instead of stars, and `solutions-released: true` under
   `problem-sheets: defaults:` if you publish solutions together with the sheets.
4. **Header boxes**: adapt the wording in `_shared/header-*.qmd` if needed.
5. **Write**: the preface in `notes/index.qmd`, chapters in `notes/` (listed in
   `notes/_quarto.yml`), sheets in `sheets/` (see "Writing" to add or remove one).
6. **First Moodle upload** (see "Uploading to Moodle"), then copy the address of the notes
   into `notes: url:` in `_module.yml`, so that the HTML sheets link to them.

## Build

From the repository folder:

```
uv run scripts/build.py          # student build: notes + sheets, then the upload folder
uv run scripts/build.py staff    # staff build: everything, every file marked -STAFF
uv run scripts/build.py --refresh  # also re-run all code in the notes (see "Code and figures")
```

| Folder | Contents | Upload? |
|---|---|---|
| `_build/student/` | what students may see | via `_build/upload/` |
| `_build/staff/` | everything, with solutions, marker notes and a red "staff copy" banner; every file name ends in `-STAFF` | **never** |
| `_build/upload/` | made from the student build **after the leak check passes** | yes |

While writing, preview one document with live reload:

```
cd sheets
uv run quarto preview problem-sheets/problem-sheet-1/problem-sheet-1.qmd
uv run quarto preview assignments/assignment-1/assignment-1-solutions.qmd --profile staff
```

Unreleased solutions show only a placeholder unless you add `--profile staff`. Keep the
`uv run` in front of `quarto` so code cells use the project's Python.

### Uploading to Moodle

- **Notes**: in Moodle, *Add an activity or resource → File*, upload `_build/upload/<code>-notes.zip`,
  click it, choose *Unzip*, open the `notes` folder, click `index.html` and choose
  *Set main file*. Next time, upload and unzip the new zip in the same place.
  After the first release of the year, add an entry to `notes/changes.qmd` (the last page of
  the notes) for every new upload, so students can see what changed.
- **Sheets**: upload the files in `_build/upload/sheets/` (each HTML file is self-contained).

### Publishing the notes on a website (optional)

Moodle is the usual place. If you also want the notes on a public website (GitHub Pages),
the repository has a workflow for it, **off by default**. It publishes the student build of
the **notes only**: it builds them on GitHub, runs the leak check, and refuses to publish if
the folder holds any sheet or solutions file at all. To turn it on, on GitHub:

1. *Settings → Pages*: set *Source* to **GitHub Actions**.
2. *Settings → Secrets and variables → Actions → Variables*: add `PUBLISH_NOTES` = `true`.
3. *Actions → Publish notes → Run workflow*. From then on it also runs on every push to
   `main` that changes anything outside `sheets/`.

The site is at `https://<you>.github.io/<repository>/`; put it in `notes: url:` in
`_module.yml`. **The site is public even though the repository is private**, and Pages on a
private repository needs a paid GitHub plan. To stop publishing, delete the variable and
unpublish the site in *Settings → Pages*.

## Releasing solutions

Every sheet has an entry in [`_module.yml`](_module.yml):

```yaml
assignments:
  assignment-1:
    deadline: 2026-10-15 12:00
    solutions-released: true    # add this line when students may see the solutions
    release-date: 2026-10-22    # shown as "Solutions released on 22 October 2026"
```

A sheet without its own `solutions-released` follows `defaults:` for its kind.

- `false` (the default): the student build leaves the solutions out completely.
- `true`: the student build includes them, without marks and marker notes, with a
  "Solutions released on …" line ("Solutions released." when `release-date` is empty).
  `show-release-note: false` leaves that line out.

Problem sheets work the same way. A sheet's own entry wins over `defaults:`; settings missing
there (or empty) come from `defaults:`. If you always publish problem-sheet solutions together
with the sheet, set `solutions-released: true` under `problem-sheets: defaults:` once. (In
modules created before v0.2.0, also delete the `solutions-released: false` lines under the
individual sheets; the rollover script removes them too.)

**Upload everything hidden, unhide when due.** A common Moodle routine is to upload all
problem-sheet solutions at the start of term as hidden files and unhide each one on its day.
For this, release them all in the build and drop the line, whose date would be wrong whenever
a file is unhidden on another day:

```yaml
problem-sheets:
  defaults:
    solutions-released: true
    show-release-note: false
```

(and no `solutions-released` under the individual sheets). The leak check then treats
these solutions as released, so **Moodle's "hidden" setting is the only protection**: check
the visibility of every file after each upload. Keep releasing assignment solutions one by one
with `solutions-released`, so that the build itself leaves them out until they are due.

**Leak check.** After every student build a check reads the same flags and looks through
`_build/student/`. It fails the build (and refuses to make the upload folder) if it finds a
staff file or the solutions of a sheet that is not released. You can run it on its own with
`uv run scripts/leak_check.py`. It also warns (without failing) about a sheet marked released
with a `release-date` before the academic year in `term` started (taken as 1 August): most
likely last year's flag, left behind when the module moved to a new year.

## New academic year

Once a year, before the first build for the new year, commit your work and run:

```
uv run scripts/rollover.py 2027/28
```

It tags the current state with last year (e.g. `2026-27`, a local tag: `git push origin 2026-27`
to back it up), so you can always see what students had that year. Then it prepares the new
year, keeping the comments in `_module.yml`:

- `_module.yml`: the new year in `term`; `solutions-released` back to `false` under
  `defaults:` and removed under each sheet (so every sheet follows `defaults:`),
  `release-date` emptied, assignment `deadline`s back to `TBC`, and
  `notes: url:` emptied;
- `notes/changes.qmd`: last year's entries replaced by "First version for 2027/28";
- every sheet: its `changes:` list removed from the front matter.

Nothing is committed. Review the changes with `git diff` and commit them, then set the new
deadlines (and `solutions-released: true` under `problem-sheets: defaults:` again if you
publish solutions together with the sheets), build, and upload to Moodle as at the start of a
new module (including the new address in `notes: url:`).

## Writing

```
_module.yml                 module code/title/term, deadlines, release flags
_shared/                    shared by everything: macros, style, filter, header boxes
  macros.tex                your maths macros (PDF and HTML); the template's are in macros-template.tex
notes/                      lecture notes (a Quarto book): add chapters in notes/_quarto.yml
sheets/
  problem-sheets/<id>/<id>.qmd, <id>-solutions.qmd
  assignments/<id>/<id>.qmd, <id>-solutions.qmd
scripts/                    build, leak check, upload, new year (Python)
docs/conventions.md         the module's conventions: notation, coordinates, ... (edit it)
_scratch/                   your old material while rewriting (not committed, not backed up)
```

To add a sheet, copy a folder (e.g. `problem-sheet-1` to `problem-sheet-2`), rename both files
to match the folder, and add an entry for it in `_module.yml`.

Sheet features (the stub sheets use the basic ones):

| You write | You get |
|---|---|
| `## Question 1: Title [2]{.difficulty}` | difficulty icons (stars by default, or your own image via `difficulty-icon` in `_module.yml`) |
| `## Question 1 [8]{.marks}` and `... [2]{.marks}` | marks, right-aligned; a warning if the parts do not add up |
| `[note]{.marking}` or `::: {.marking}` | notes for markers (staff build only) |
| `::: {.infobox}` | a framed box |
| `{{< sheet deadline >}}` | a setting from `_module.yml` for this sheet |
| `see {{< notes thm-FTC >}} of the lecture notes` | "see Theorem 2.1 of the lecture notes"; in HTML, a link to it in the notes on Moodle (see below) |

**Corrections after release.** List them in the front matter of the sheet (or its solutions)
you corrected; each shows as an "Updated 14 October 2026: ..." line under the header,
newest first. Without `changes`, nothing is shown. For an assignment, also post a Moodle
announcement.

```yaml
---
title: "Problem Sheet 1"
changes:
  - date: 2026-10-14
    text: "Question 2(a): the upper limit of the integral is $1$, not $2$."
---
```

The rationale behind having them in the frontmatter rather than directly in the text
is that the frontmatter is easier to find and edit, and helps with clean-up when rolling
the project over to a new year.

### Parts of a question (lists)

Write parts as `(a)`, `(b)`, ... (or `(i)`, `1.`, `-`); the label shows as written in both PDF
and HTML. Everything after the first paragraph of a part (more paragraphs, displayed
equations, code cells, nested lists) is indented by 4 spaces, so it lines up with the text
after `(a) `:

```
(a) The integrating factor is $\mathrm{e}^{2t}$. [1]{.marks}

    Integrating gives
    $$
    x(t) = \mathrm{e}^{-t} + C \, \mathrm{e}^{-2t}.
    $$ [2]{.marks}

    (i) A nested part, indented by 4 more spaces.

(b) Next part.
```

Every paragraph of a part then lines up with its first line, with the label hanging to the
left. A paragraph that is not indented is not part of any part: it sits at the margin, and
the next part continues the numbering. Use this for context that holds from that point on:

```
(b) Find the equilibrium.

Now assume that each year we remove $c$ adults from the population.

(c) Find the new equilibrium.
```

### References to the notes

`{{< notes label >}}` takes any cross-reference label from the notes (`sec-…`, `thm-…`,
`eq-…`, `fig-…`, ...) and gives its name and number, e.g. "Section 2.3" or "Chapter 2". The
numbers come from the last build of the notes (in `_shared/generated/notes-xref.json`, which
you commit with the notes), so after changing the notes, rebuild them before the sheets;
`uv run scripts/build.py` does this. An unknown label gives a warning and shows as
**[label?]**.

For links in the HTML sheets, upload the notes to Moodle once, open them there and copy the
address of the page (it contains `pluginfile.php`) into `notes: url:` in `_module.yml`. The
address stays the same when you upload new versions of the notes to the same File resource.
The PDF sheets show the number only.

### Code and figures

**Python figures.** Code cells (```` ```{python} ````) run in the project environment. Shared
helpers are in `src/moduletools/` and can be imported from any chapter or sheet:

```python
from moduletools import apply_style, colours, set_zero_axes
apply_style()                                   # module-wide figure style
ax.plot(x, y, color=colours["purple"])          # palette colours
```

In the notes, code results are stored in `notes/_freeze/` (committed), and a chapter runs
again only when it changes. If you change `src/moduletools`, rebuild with `--refresh`.

**TikZ figures.** Put a standalone LaTeX file (`\documentclass{standalone}`) in a `figs/`
folder next to the chapter or sheet, e.g. `sheets/problem-sheets/problem-sheet-1/figs/circle.tex`.
Before every render it is compiled to `.pdf` and `.svg`. Include it **without an extension**,
and the PDF output uses the `.pdf` while the HTML uses the `.svg`:

```markdown
![Caption.](figs/circle){#fig-circle width=40% fig-alt="Description."}
```

Figures can use the palette colours after `\input{palette.tex}`.

A custom `difficulty-icon` (e.g. `sheets/figs/bolt.tex`) should be drawn in one colour,
`accent` (after `\input{palette.tex}`): the PDF shows the icon in the colours it was drawn
in, while the HTML recolours every fill and stroke to the theme accent, so it stays readable
in dark mode.

### Maths and LaTeX packages

The HTML shows maths with MathJax, which understands maths-mode LaTeX (including the AMS
packages) but cannot load packages: `\usepackage` works in the PDF only. So:

- **Notation:** define it in `_shared/macros.tex` with `\newcommand` instead of loading a
  package. It works in PDF and HTML. The template already provides `\dd`, `\dv`, `\pdv`
  (instead of the `physics` package) and bold vectors `\bfx`, `\bfE`, ..., `\bfzero` (see
  `_shared/macros-template.tex`). To change one, define it again in `macros.tex`: your
  version replaces the template's.
- **Figures:** standalone `figs/*.tex` files are compiled by LaTeX on their own, so they can
  load any package (`tikz`, `pgfplots`, `siunitx`, ...).
- **Layout** (boxes, marks, parts): use the features above, which look the same in both.

If you need a package that none of these covers, open an issue on the template repository.

### Colours

All colours are defined once in [`_shared/palette.yml`](_shared/palette.yml) (Warwick brand
colours at 100%; tints of 80, 60, 40 and 20% are generated). Use them as `\color{brand-coral-60}`
in LaTeX or `var(--brand-coral-60)` in CSS. The `roles` section sets what the template uses:
the accent (headings, marks, boxes, links) is purple, and lavender in dark mode. Only purple
is dark enough for text on white; use the other colours for fills and highlights.

### Settings on your computer only

Create `_local.yml` (not committed) to override anything in `_module.yml` on your machine.
Do not put release flags there: the committed `_module.yml` is the record of what was released.

### Old material

Put old versions you want at hand while rewriting (old LaTeX sheets, etc.) in `_scratch/`.
It is ignored by git and by Quarto, and it is **not backed up**: delete it when you are done.

### Importing LaTeX (sheets and notes)

To start from existing LaTeX, import a problem sheet or assignment file by file (questions
and solutions separately), or a whole set of lecture notes from its main file:

```
uv run scripts/import_latex.py sheet _scratch/old/ps3.tex sheets/problem-sheets/problem-sheet-3/problem-sheet-3.qmd
uv run scripts/import_latex.py sheet _scratch/old/ps3-sol.tex sheets/problem-sheets/problem-sheet-3/problem-sheet-3-solutions.qmd --force
uv run scripts/import_latex.py notes _scratch/old-notes/main.tex --force
```

**Sheets**: the first level of `enumerate` becomes `## Question N`, the next `(a)`, `(b)`, ...
and the next `(i)`, `(ii)`, ... **Notes**: one `notes/chapterN.qmd` per `\chapter` (per
`\section` for article-class notes), following `\input` and `\include`; the text before the
first chapter goes to `_scratch/imported-preface.md`. In both:

- maths is kept as written; `align`, `gather`, ... become their Quarto forms
- theorem-like environments (theorem, lemma, corollary, proposition, conjecture, definition,
  example, exercise, remark, solution, also under your own `\newtheorem` names) become
  Quarto's numbered blocks; `proof` becomes `::: {.proof}`; other `\newtheorem`
  environments become a plain block with a bold title
- `\label` and `\ref`/`\eqref`/`\cref` become cross-references (`@eq-...`, `@thm-...`,
  `@sec-...`, `@fig-...`, `@tbl-...`); `\cite` stays a citation
- figures are copied into `figs/` (a PDF figure also gets an `.svg` for the HTML)
- `\ifdefined\x ... \else ... \fi` keeps what LaTeX would typeset; page layout commands and
  boxes (`mdframed`, ...) are dropped, keeping their content

If the old sheets mark difficulty with macros of their own, name them with `--difficulty`
(macro=level, levels 1 to 3), e.g. `--difficulty easy=1,medium=2,hard=3`: `\medium` becomes
`[2]{.difficulty}`, in the `## Question N` heading when a question starts with it. Without the
option, the report suggests it when the source defines macros named like easy, medium or hard.

Then review:

1. **The report** at the end lists what it could not convert, with line numbers in the new
   files: your own text commands, unresolved references, commands from packages that are not
   available (such as `physics`' `\abs`), and a `thebibliography` list. Unconverted
   LaTeX stays in the file as `` `\easy`{=latex} ``: replace it or delete it. For sheets, it
   also lists references by number such as "Definition 2.12": replace those to the notes by
   `{{< notes label >}}` (see the sheet features above); the report suggests the label with that number, from
   the last build of the notes, but check it, as old sheets may have old numbers.
2. **Macros** the source uses are collected in `_scratch/imported-macros.tex`: copy the ones
   you need into `_shared/macros.tex` (the template's own, like `\dd` or `\bfx`, are left out).
   A `.bib` file is copied to `_scratch/`: merge it into `notes/refs.bib`.
3. **Notes**: put the chapter list the report prints into `notes/_quarto.yml`.
4. **Read and build**: titles, notes such as "see the lecture notes", and anything laid out by
   hand need a human eye. Render each imported file on its own
   (`cd sheets && uv run quarto render <file>`), or all sheets with
   `uv run scripts/build.py --only sheets`: naming several files in one `quarto render`
   command fails.

`--force` replaces existing files (such as the stubs the wizard created). If the report warns
that paragraphs seem to be missing, compare with the source and open an issue on the template.

## Template and module files

Some files belong to the template and work the same in every module; others are yours to edit.
Keeping to this split means template updates can be applied to your module without
overwriting your work.

**Yours (edit freely):**

- `_module.yml`: module code, title, term, deadlines, release flags
- `_shared/macros.tex`, `_shared/palette.yml`, `_shared/header-*.qmd`
- the notes chapters, `notes/changes.qmd` (changes for students), `notes/_quarto.yml`
  (title, chapter list) and `notes/refs.bib`
- the sheets in `sheets/problem-sheets/` and `sheets/assignments/`, and all `figs/`
- `pyproject.toml`: add the Python packages your code cells need (then `uv sync`)
- `docs/conventions.md`: the module's notation and other choices (starts with examples)

**Template (do not edit in a module):** everything else in `_shared/`, `scripts/` and
`src/moduletools/`, `sheets/_quarto*.yml` and `.github/workflows/`. Each of these files starts with a line saying
so. `_shared/generated/` is made by the scripts: never edit it by hand. If a template file
does not do what you need, open an issue on the template repository instead.

`.copier-answers.yml` records your answers to the setup questions; do not edit it.

## Template updates

When the template gets fixes or features, apply them with [copier](https://copier.readthedocs.io/):

```
git status                 # commit your work first
uvx copier update --defaults   # latest template release, keeping your answers
git diff                   # review what changed
uv sync
uv run scripts/build.py    # check both builds
uv run scripts/build.py staff
```

Only template files change; your notes, sheets and settings are left alone. The starter
content (`notes/chapter1.qmd` and the sheet folders the wizard created) is made only when the
module is created: if you delete it, an update does not bring it back. Two files mix
both (`notes/_quarto.yml` and `pyproject.toml`): if you and the template changed the same
lines, copier marks the conflict in the file (`<<<<<<<`) for you to resolve. Then commit.

## Credits

The PDF font choice (Domitian) follows *Quarto Lecture Notes* by Thomas Hudson (MIT licence).
