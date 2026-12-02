# Template file: do not edit it in a module (see "Template and module files" in README.md).
"""Roll the module over to a new academic year.

    uv run scripts/rollover.py 2027/28

Needs a clean git tree (commit your work first). Then:

1. Tags the current state with last year (e.g. `2026-27`), as the record of what was
   released that year. A local tag: push it with `git push origin 2026-27` if you like.
2. _module.yml: the new year in `term` (keeping "Term N, "), `solutions-released` back to
   false in `defaults` and removed under each sheet (so every sheet follows `defaults`),
   `release-date` emptied, assignment `deadline`
   back to TBC, `notes: url:` emptied. Edited as text, so comments are kept.
3. notes/changes.qmd: the entries replaced by "First version for 2027/28".
4. Every sheet: the `changes:` list removed from its front matter.

Nothing is committed: review with `git diff`, then commit.
"""

from __future__ import annotations

import re
import shutil
import subprocess
import sys
from pathlib import Path

import moduleconf

ROOT = moduleconf.ROOT
MODULE = ROOT / "_module.yml"
CHANGES = ROOT / "notes" / "changes.qmd"

# `key: value   # comment` -> key, value, comment (value without the comment)
KEY_RE = re.compile(r"^(?P<key>\s*[\w-]+:)(?P<value>[^#\n]*?)(?P<comment>\s+#.*)?$")


def git(*args: str) -> subprocess.CompletedProcess:
    return subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True,
                          encoding="utf-8", errors="replace")


def edit_module(text: str, old_year: str, new_year: str) -> tuple[str, dict[str, int]]:
    """_module.yml for the new year, and how many lines of each kind changed."""
    counts = {"term": 0, "solutions-released": 0, "release-date": 0, "deadline": 0,
              "notes url": 0}
    section = entry = None
    lines = []
    for line in text.splitlines(keepends=True):
        body = line.rstrip("\r\n")
        end = line[len(body):]
        if re.match(r"^[\w-]+:", body):
            section, entry = body.split(":")[0], None
        elif re.match(r"^  [\w-]+:\s*(#.*)?$", body):
            entry = body.split(":")[0].strip()
        match = KEY_RE.match(body)
        if match:
            key, value = match["key"].strip()[:-1], match["value"].strip()
            comment = match["comment"] or ""
            new = None
            if key == "term" and section == "module" and old_year in value:
                new = match["key"] + " " + value.replace(old_year, new_year)
            elif key == "solutions-released" and entry not in (None, "defaults"):
                # A sheet's own line (true or false) would override defaults (#57):
                # remove it, so the sheet follows defaults, which is set to false below
                if value.lower() in ("true", "yes", "on"):
                    counts["solutions-released"] += 1
                continue
            elif key == "solutions-released" and value.lower() in ("true", "yes", "on"):
                new = match["key"] + " false"
            elif key == "release-date" and value not in ("", "~", "null", '""', "''"):
                new = match["key"]
            elif key == "deadline" and section == "assignments" and value != "TBC":
                new = match["key"] + " TBC"
            elif key == "url" and section == "notes" and value not in ("", '""', "''"):
                new = match["key"] + ' ""'
                key = "notes url"
            if new is not None:
                counts[key] += 1
                body = new + comment
        lines.append(body + end)
    return "".join(lines), counts


def edit_changes(text: str, old_year: str, new_year: str) -> str | None:
    """notes/changes.qmd with only "First version for <new year>" (None: no heading found)."""
    match = re.search(r"^# .*$", text, re.M)
    if not match:
        return None
    head, rest = text[: match.end()], text[match.end():]
    # Keep the paragraphs before the first entry (a list item or a **date**)
    intro = []
    for para in re.split(r"\n\s*\n", rest.strip()):
        if re.match(r"\s*([-*+] |\*\*|\d+\. )", para):
            break
        intro.append(para.replace(old_year, new_year))
    parts = [head, *intro, f"- First version for {new_year}."]
    return "\n\n".join(parts) + "\n"


def remove_changes(text: str) -> str | None:
    """The sheet without `changes:` in its front matter (None: it had none)."""
    lines = text.splitlines(keepends=True)
    if not lines or lines[0].strip() != "---":
        return None
    out, skipping, found, i = [lines[0]], False, False, 1
    while i < len(lines) and lines[i].strip() != "---":
        line = lines[i]
        if re.match(r"^changes\s*:", line):
            skipping = found = True
        elif skipping and (line[:1] in (" ", "\t", "-") or not line.strip()):
            pass  # part of the changes list
        else:
            skipping = False
            out.append(line)
        i += 1
    return "".join(out + lines[i:]) if found else None


def main() -> int:
    if len(sys.argv) != 2 or not re.fullmatch(r"\d{4}/\d{2}", sys.argv[1]):
        sys.exit("Usage: uv run scripts/rollover.py YYYY/YY   (e.g. 2027/28)")
    new_year = sys.argv[1]
    if int(new_year[5:]) != (int(new_year[:4]) + 1) % 100:
        sys.exit(f"{new_year} is not an academic year (e.g. 2027/28).")

    conf = moduleconf.load()
    old_year = moduleconf.academic_year(conf)
    if not old_year:
        sys.exit("`term` in _module.yml does not end with an academic year (e.g. 2026/27).")
    if old_year == new_year:
        sys.exit(f"The module is already set to {new_year}.")
    if not shutil.which("git"):
        sys.exit("git is not installed: the rollover tags last year's state with git.")
    status = git("status", "--porcelain")
    if status.returncode != 0:
        sys.exit("This folder is not a git repository: the rollover tags last year's state "
                 "with git. Set up git first (see README.md).")
    if status.stdout.strip():
        sys.exit("There are uncommitted changes (git status). Commit them first, so that "
                 "last year's tag and the rollover's own changes stay separate.")
    tag = old_year.replace("/", "-")
    if git("rev-parse", "-q", "--verify", f"refs/tags/{tag}").returncode == 0:
        sys.exit(f"The tag {tag} already exists: has the module been rolled over already?")

    # Prepare every edit before changing anything
    module_text, counts = edit_module(MODULE.read_text(encoding="utf-8"), old_year, new_year)
    changes_text = None
    if CHANGES.exists():
        changes_text = edit_changes(CHANGES.read_text(encoding="utf-8"), old_year, new_year)
    sheets = {}
    for kind in moduleconf.KINDS:
        for path in sorted((ROOT / "sheets" / kind).glob("*/*.qmd")):
            new = remove_changes(path.read_text(encoding="utf-8"))
            if new is not None:
                sheets[path] = new

    result = git("tag", tag)
    if result.returncode != 0:
        sys.exit(f"Could not create the tag {tag}:\n{result.stderr}")
    MODULE.write_text(module_text, encoding="utf-8", newline="")
    if changes_text is not None:
        CHANGES.write_text(changes_text, encoding="utf-8", newline="")
    for path, text in sheets.items():
        path.write_text(text, encoding="utf-8", newline="")

    # Check the result as the build will read it
    new_conf = moduleconf.load()
    still = [f"{kind}/{sheet_id}" for kind in moduleconf.KINDS
             for sheet_id in new_conf.get(kind) or {}
             if moduleconf.is_released(new_conf, kind, sheet_id)]

    print(f"Tagged last year's state as {tag} (local tag; `git push origin {tag}` to back it up).")
    print(f"\n_module.yml: term set to {moduleconf.academic_year(new_conf)}; "
          f"{counts['solutions-released']} released sheet(s) or default reset "
          "(sheets now follow defaults), "
          f"{counts['release-date']} release-date emptied, "
          f"{counts['deadline']} deadline set to TBC"
          + (", notes url emptied." if counts["notes url"] else "."))
    if changes_text is not None:
        print(f"notes/changes.qmd: entries replaced by \"First version for {new_year}\".")
    else:
        print("notes/changes.qmd: not found or no heading; update it by hand.")
    print(f"Sheets: changes removed from {len(sheets)} file(s)"
          + (": " + ", ".join(p.name for p in sheets) if sheets else "."))
    if still:
        print(f"\nWARNING: still released (check _local.yml): {', '.join(still)}",
              file=sys.stderr)
    print("""
Next:
  1. git diff                 review the changes, then commit them
  2. _module.yml              new assignment deadlines (now TBC); under problem-sheets:
                              defaults:, set solutions-released: true again if you publish
                              solutions together with the sheets
  3. uv run scripts/build.py  build, upload the notes to Moodle, then paste their new
                              address into notes: url: in _module.yml""")
    return 1 if still else 0


if __name__ == "__main__":
    sys.exit(main())
