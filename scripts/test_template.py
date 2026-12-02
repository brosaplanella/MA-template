# /// script
# requires-python = ">=3.11"
# dependencies = ["pyyaml>=6"]
# ///
"""Test the copier template: generate modules from the working copy and build them.

Sets: defaults (generate only), small (2 + 1 sheets, with a TikZ figure and a code cell
added and a LaTeX sheet and LaTeX notes imported with scripts/import_latex.py; both builds; a planted leak
must make the leak check fail, and a sheet among the notes the pages check), no-assignments (student build). Also run on Ubuntu and macOS by .github/workflows/test-template.yml.

    uv run scripts/test_template.py            all answer sets
    uv run scripts/test_template.py small      one set (defaults, small, no-assignments)

Modules are generated into _scratch/test-template/<set>/ (cleared first, kept afterwards
for inspection: cd there and `uv run quarto preview ...`). Uncommitted changes to the
template are included. Needs uv; copier is run with uvx.
"""

import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

import yaml

REPO = Path(__file__).resolve().parent.parent
OUT = REPO / "_scratch" / "test-template"

BASE = {"module_code": "MA999", "module_title": "Test Module", "lecturer": "A. Lecturer"}

# name: (answers, builds to run). "small" also gets a TikZ figure, a Python code cell and
# a planted leak (see add_extras and check_leak_detected).
SETS = {
    "defaults": ({}, []),
    "small": ({"n_problem_sheets": 2, "n_assignments": 1}, ["student", "staff"]),
    "no-assignments": ({"n_problem_sheets": 1, "n_assignments": 0}, ["student"]),
}

TIKZ = r"""\documentclass[tikz, border=2pt]{standalone}
\begin{document}
\begin{tikzpicture}
  \draw (0, 0) circle (1);
  \node at (0, 0) {$x^2$};
\end{tikzpicture}
\end{document}
"""

CODE_CELL = """
```{python}
#| label: fig-test-cell
#| fig-cap: "A test figure from a code cell."
import matplotlib.pyplot as plt
from moduletools import apply_style
apply_style()
fig, ax = plt.subplots(figsize=(3, 2))
ax.plot([0, 1], [0, 1])
plt.show()
```

```{python}
#| label: fig-test-pair
#| fig-cap: "Two panels (subfigures, numbered from their parent by notes_xref.py)."
#| fig-subcap: ["Left.", "Right."]
#| layout-ncol: 2
for slope in (1, -1):
    fig, ax = plt.subplots(figsize=(2, 2))
    ax.plot([0, 1], [0, slope])
    plt.show()
```
"""


LATEX_SHEET = r"""\documentclass{article}
\usepackage{physics,mathtools}
\newcommand{\R}{\mathbb{R}}
\newcommand{\medium}{(M)\;}
\newcommand{\hard}{(H)\;}
\begin{document}
\maketitle
\begin{enumerate}
  \item \medium Solve $\dv{y}{x} = y$ for $x \in \R$ and $\abs{x} < 1$.
  \begin{enumerate}
    \item A first part, with
    \begin{align*}
      y &= e^{x}, \\
      \bfx &= \bfzero.
    \end{align*}
    \item \hard A second part, as in Definition~2.1.
  \end{enumerate}
  \item Another question; the \hard{} ones are long.
\end{enumerate}
\end{document}
"""


LATEX_NOTES = {
    "main.tex": r"""\documentclass{book}
\newtheorem{thm}{Theorem}[chapter]
\newtheorem{assumption}{Assumption}
\newcommand{\R}{\mathbb{R}}
\begin{document}
\frontmatter
\maketitle
A preface.
\mainmatter
\include{ch1}
\input{ch2}
\end{document}
""",
    "ch1.tex": r"""\chapter{First}\label{ch:first}
\ifdefined\lecturerversion Only for the lecturer. \else For everyone. \fi
\section{Energy}\label{sec:energy}
\begin{equation}\label{eq:energy}
E = m c^2, \quad x \in \R
\end{equation}
\begin{thm}[Main]\label{thm:main}
By equation~\eqref{eq:energy}, $\dv{E}{m} = c^2$.
\end{thm}
\begin{proof}
Differentiate.
\end{proof}
\begin{assumption}
Things are nice.
\end{assumption}
""",
    "ch2.tex": r"""\chapter{Second}
See Theorem~\ref{thm:main} in Section~\ref{sec:energy}. \\
\begin{mdframed}
\begin{align}
a &= b \label{eq:ab} \\
c &= d
\end{align}
\end{mdframed}
By \eqref{eq:ab}, done.
""",
}


def import_latex_notes(dest: Path) -> list[str]:
    """Import LATEX_NOTES as the notes (scripts/import_latex.py notes) and check the result."""
    source = dest / "_scratch" / "old-notes"
    source.mkdir(parents=True, exist_ok=True)
    for name, text in LATEX_NOTES.items():
        (source / name).write_text(text, encoding="utf-8")
    run(["uv", "run", "scripts/import_latex.py", "notes", str(source / "main.tex"), "--force"], dest)
    notes = dest / "notes"
    text = "\n".join((notes / f"chapter{i}.qmd").read_text(encoding="utf-8") for i in (1, 2))
    expected = ["# First {#sec-first}", "For everyone.", "{#eq-energy}", "::: {#thm-main}",
                "## Main", "@eq-energy", "::: proof", "**Assumption.**", "@thm-main",
                "@sec-energy", "{#eq-ab}", "@eq-ab", "\\begin{aligned}"]
    problems = [f"import_latex notes: '{e}' missing" for e in expected if e not in text]
    problems += [f"import_latex notes: '{u}' left" for u in ("{=latex}", "Only for the lecturer",
                                                             "mdframed", "\\label") if u in text]
    if "A preface." not in (dest / "_scratch" / "imported-preface.md").read_text(encoding="utf-8"):
        problems.append("import_latex notes: preface not in _scratch/imported-preface.md")
    # The review step: the chapter list and \R (here: the template's \mathbb{R})
    quarto = notes / "_quarto.yml"
    quarto.write_text(quarto.read_text(encoding="utf-8").replace(
        "    - chapter1.qmd\n", "    - chapter1.qmd\n    - chapter2.qmd\n"), encoding="utf-8")
    chapter1 = notes / "chapter1.qmd"
    chapter1.write_text(chapter1.read_text(encoding="utf-8").replace("\\R", "\\mathbb{R}"),
                        encoding="utf-8")
    return problems


def import_latex_sheet(dest: Path) -> list[str]:
    """Import LATEX_SHEET over problem sheet 2 (scripts/import_latex.py) and check the result."""
    source = dest / "_scratch" / "old-sheet.tex"
    source.parent.mkdir(exist_ok=True)
    source.write_text(LATEX_SHEET, encoding="utf-8")
    qmd = dest / "sheets" / "problem-sheets" / "problem-sheet-2" / "problem-sheet-2.qmd"
    report = run(["uv", "run", "scripts/import_latex.py", "sheet", str(source),
                  qmd.relative_to(dest).as_posix(), "--force",
                  "--difficulty", "medium=2,hard=3"], dest)
    text = qmd.read_text(encoding="utf-8")
    macros = dest / "_scratch" / "imported-macros.tex"
    expected = ["## Question 1 [2]{.difficulty}", "## Question 2", "(a) A first part",
                "(b) [3]{.difficulty} A second part", "the [3]{.difficulty} ones",
                "\\begin{aligned}"]
    problems = [f"import_latex: '{e}' missing" for e in expected if e not in text]
    if "{=latex}" in text:
        problems.append("import_latex: raw LaTeX left in the output")
    collected = macros.read_text(encoding="utf-8") if macros.exists() else ""
    if "\\R}" not in collected:
        problems.append("import_latex: \\R not collected in _scratch/imported-macros.tex")
    if "\\medium" in collected:
        problems.append("import_latex: difficulty macro \\medium in _scratch/imported-macros.tex")
    # The report: the physics command used (nothing about mathtools), the reference by number
    for e in ("physics, not available", "\\abs (1)", ": Definition 2.1"):
        if e not in report:
            problems.append(f"import_latex: '{e}' missing from the report")
    if "mathtools" in report:
        problems.append("import_latex: mathtools reported, although none of its commands is used")
    # \R and \abs are not in macros.tex, so the build would fail: replace them
    qmd.write_text(text.replace("\\R", "\\mathbb{R}").replace("\\abs{x}", "|x|"), encoding="utf-8")
    return problems


def run(cmd: list[str], cwd: Path, expect_failure: bool = False) -> str:
    """Run cmd in cwd and return its standard output."""
    env = {k: v for k, v in os.environ.items() if k != "VIRTUAL_ENV"}
    print("  $", " ".join(cmd), "(expecting failure)" if expect_failure else "")
    result = subprocess.run(cmd, cwd=cwd, env=env, capture_output=True, text=True,
                            encoding="utf-8", errors="replace")
    if expect_failure and result.returncode == 0:
        raise SystemExit(f"FAILED: {' '.join(cmd)} succeeded, but should have failed (in {cwd})")
    if not expect_failure and result.returncode != 0:
        print(result.stdout[-4000:], result.stderr[-4000:], sep="\n")
        raise SystemExit(f"FAILED: {' '.join(cmd)} (in {cwd})")
    return result.stdout


def add_extras(dest: Path) -> None:
    """A TikZ figure (pdflatex, dvisvgm, Ghostscript) and a code cell (Jupyter, moduletools)."""
    figs = dest / "sheets" / "problem-sheets" / "problem-sheet-1" / "figs"
    figs.mkdir(parents=True, exist_ok=True)
    (figs / "test-figure.tex").write_text(TIKZ, encoding="utf-8")
    chapter = dest / "notes" / "chapter1.qmd"
    chapter.write_text(chapter.read_text(encoding="utf-8") + CODE_CELL, encoding="utf-8")


def check_extras(dest: Path) -> list[str]:
    figs = dest / "sheets" / "problem-sheets" / "problem-sheet-1" / "figs"
    problems = [f"TikZ figure not built: {name}" for name in ("test-figure.pdf", "test-figure.svg")
                if not (figs / name).exists()]
    # Subfigures in the label map for {{< notes >}}: numbered from their parent, as Quarto does
    xref = json.loads((dest / "_shared" / "generated" / "notes-xref.json").read_text(encoding="utf-8"))
    parent = xref.get("fig-test-pair", {}).get("number")
    for key, letter in (("fig-test-pair-1", "a"), ("fig-test-pair-2", "b")):
        got = xref.get(key, {}).get("number")
        if parent is None or got != f"{parent} ({letter})":
            problems.append(f"notes-xref.json: {key} numbered {got!r}, expected '{parent} ({letter})'")
    return problems


def check_leak_detected(dest: Path) -> None:
    """Plant a staff copy of a solution in the student build: the leak check must fail."""
    staff = dest / "_build" / "staff" / "sheets" / "problem-sheets" / "problem-sheet-1"
    planted = dest / "_build" / "student" / "sheets" / "problem-sheets" / "problem-sheet-1"
    copy = planted / "problem-sheet-1-solutions-STAFF.html"
    shutil.copy(staff / copy.name, copy)
    run(["uv", "run", "scripts/leak_check.py"], dest, expect_failure=True)
    copy.unlink()
    run(["uv", "run", "scripts/leak_check.py"], dest)


def check_pages(dest: Path) -> None:
    """The pages check passes on the student notes, and fails on them with a released sheet."""
    notes = dest / "_build" / "student" / "notes"
    run(["uv", "run", "scripts/pages_check.py", "_build/student/notes"], dest)
    run(["uv", "run", "scripts/pages_check.py", "_build/student"], dest, expect_failure=True)
    sheet = dest / "_build" / "student" / "sheets" / "problem-sheets" / "problem-sheet-1"
    copy = notes / "sheet.html"   # a released sheet, renamed: only its marker gives it away
    shutil.copy(sheet / "problem-sheet-1.html", copy)
    run(["uv", "run", "scripts/pages_check.py", "_build/student/notes"], dest, expect_failure=True)
    copy.unlink()


def check_layout(dest: Path, answers: dict) -> list[str]:
    """Problems with the generated files: sheet folders and _module.yml entries."""
    problems = []
    conf = yaml.safe_load((dest / "_module.yml").read_text(encoding="utf-8"))
    for kind, stem, key, default in [("problem-sheets", "problem-sheet", "n_problem_sheets", 10),
                                     ("assignments", "assignment", "n_assignments", 4)]:
        n = answers.get(key, default)
        folder = dest / "sheets" / kind
        found = sorted(p.name for p in folder.iterdir()) if folder.exists() else []
        expected = sorted(f"{stem}-{i}" for i in range(1, n + 1))
        if found != expected:
            problems.append(f"{kind}: folders {found}, expected {expected}")
        for i in range(1, n + 1):
            for suffix in ("", "-solutions"):
                if not (folder / f"{stem}-{i}" / f"{stem}-{i}{suffix}.qmd").exists():
                    problems.append(f"missing {stem}-{i}{suffix}.qmd")
        entries = sorted(k for k in (conf.get(kind) or {}) if k != "defaults")
        if entries != expected:
            problems.append(f"_module.yml {kind}: {entries}, expected {expected}")
    for path in dest.rglob("*"):
        if path.is_file() and (path.suffix == ".jinja" or "[[" in path.name or "[%" in path.name):
            problems.append(f"unrendered file {path.relative_to(dest)}")
    return problems


def test(name: str) -> list[str]:
    answers, builds = SETS[name]
    dest = OUT / name
    print(f"\n== {name}: {answers or 'default answers'}")
    data = []
    for key, value in {**BASE, **answers}.items():
        data += ["--data", f"{key}={value}"]
    run(["uvx", "copier", "copy", "--defaults", "--vcs-ref", "HEAD", *data,
         str(REPO), str(dest)], REPO)
    problems = check_layout(dest, answers)
    if builds:
        run(["uv", "sync"], dest)
        if name == "small":
            problems += import_latex_sheet(dest)
            problems += import_latex_notes(dest)
            add_extras(dest)
        for profile in builds:
            run(["uv", "run", "scripts/build.py", profile], dest)  # includes the leak check
    if name == "small":
        problems += check_extras(dest)
        check_leak_detected(dest)
        check_pages(dest)
    return problems


def main() -> None:
    names = sys.argv[1:] or list(SETS)
    unknown = [n for n in names if n not in SETS]
    if unknown:
        raise SystemExit(f"Unknown set(s) {unknown}; choose from {list(SETS)}")
    for name in names:
        shutil.rmtree(OUT / name, ignore_errors=True)
    OUT.mkdir(parents=True, exist_ok=True)
    failed = {}
    for name in names:
        problems = test(name)
        if problems:
            failed[name] = problems
    print()
    for name, problems in failed.items():
        print(f"{name}:", *problems, sep="\n  ")
    if failed:
        raise SystemExit("Template test FAILED")
    print(f"Template test passed: {', '.join(names)} (modules in {OUT.relative_to(REPO)})")


if __name__ == "__main__":
    main()
