#!/usr/bin/env python3
"""Build Trade-Journal.zip (next to this folder) to give to other people.

Ships the app with an EMPTY trades.js, so your own trades are never included.
Run again after any change:  python make_share_zip.py
"""
import pathlib
import zipfile

here = pathlib.Path(__file__).resolve().parent
out = here.parent / "Trade-Journal.zip"
SHIP = ["index.html", "journal.py", "install_skill.py", "README.md", "skill/SKILL.md"]
EMPTY = ("// Trading journal data. Written by journal.py — edit by hand only if you keep it valid JSON.\n"
         "// index.html reads this file; every trade is one object in the list.\n"
         "window.TRADES = [];\n")

with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
    for name in SHIP:
        z.write(here / name, f"trade-journal/{name}")
    z.writestr("trade-journal/trades.js", EMPTY)

print(f"Built {out}")
with zipfile.ZipFile(out) as z:
    for i in z.infolist():
        print(f"  {i.filename}  ({i.file_size:,} bytes)")
