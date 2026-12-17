#!/usr/bin/env python3
"""Install the trade-journal skill for Claude Code, pointed at THIS folder.

Run it once after you unzip / move the journal folder:
    python install_skill.py        (Windows)
    python3 install_skill.py       (Mac / Linux)

It writes ~/.claude/skills/trade-journal/SKILL.md. After that, in any new Claude Code
session, say "I entered a trade" and Claude asks the journal questions and logs your answers.
Moved the folder? Run this again.
"""
import os
import pathlib
import shutil

here = pathlib.Path(__file__).resolve().parent
template = (here / "skill" / "SKILL.md").read_text(encoding="utf-8")
python = "python" if os.name == "nt" else "python3"

text = (template
        .replace("{{JOURNAL_DIR_POSIX}}", here.as_posix())
        .replace("{{JOURNAL_DIR}}", str(here))
        .replace("{{SEP}}", os.sep)
        .replace("{{PYTHON}}", python))

dest = pathlib.Path.home() / ".claude" / "skills" / "trade-journal" / "SKILL.md"
dest.parent.mkdir(parents=True, exist_ok=True)
if dest.exists() and dest.read_text(encoding="utf-8") != text:
    shutil.copyfile(dest, dest.with_suffix(".md.bak"))
    print(f"(previous skill kept as {dest.with_suffix('.md.bak')})")
dest.write_text(text, encoding="utf-8")

print(f"Installed the trade-journal skill -> {dest}")
print(f"Journal folder: {here}")
print('Start a NEW Claude Code session and say "I entered a trade".')
