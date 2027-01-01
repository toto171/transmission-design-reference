#!/usr/bin/env python3
"""Build Book Revision B through toolpaths, so latexmk is found on any machine.

    python 09_Tools/build_book.py                # whole book (run first)
    python 09_Tools/build_book.py p03            # one part (p01 ... p11)
    python 09_Tools/build_book.py --outdir DIR   # build somewhere other than build/

One-part builds take references from the .aux files of the last whole-book build
in the same output folder (01_Book/RevB/README.md).
"""
import argparse
import os
import subprocess
import sys

import toolpaths

REVB = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "01_Book", "RevB")
ROMAN = ["I", "II", "III", "IV", "V", "VI", "VII", "VIII", "IX", "X", "XI"]


def main():
    ap = argparse.ArgumentParser(description="Build Book Revision B.")
    ap.add_argument("part", nargs="?", help="p01 ... p11; omit for the whole book")
    ap.add_argument("--outdir", default="build")
    args = ap.parse_args()

    toolpaths.ensure_path()
    outdir = os.path.abspath(os.path.join(REVB, args.outdir)).replace("\\", "/")

    # pdflatex writes each included file's .aux beside its path, so the folders must exist.
    for folder, subfolders, files in os.walk(REVB):
        subfolders[:] = [s for s in subfolders if s not in ("_superseded", "build", "tools")]
        if any(f.endswith(".tex") for f in files):
            os.makedirs(os.path.join(outdir, os.path.relpath(folder, REVB)), exist_ok=True)

    cmd = [toolpaths.require("latexmk"), "-pdf", "-interaction=nonstopmode", f"-outdir={outdir}"]
    if not args.part:
        return subprocess.run(cmd + ["main.tex"], cwd=REVB).returncode

    # A -pretex argument loses its backslashes on the way through latexmk on Windows,
    # so the part is selected by a small driver file instead.
    job = "Part" + ROMAN[int(args.part.lstrip("p")) - 1]
    driver = os.path.join(REVB, f"_tmp_{args.part}.tex")  # _tmp* is git-ignored
    with open(driver, "w", encoding="utf-8") as f:
        f.write(f"\\def\\revbonly{{{args.part}}}\\input{{main.tex}}\n")
    try:
        return subprocess.run(cmd + [f"-jobname={job}", os.path.basename(driver)], cwd=REVB).returncode
    finally:
        os.remove(driver)


if __name__ == "__main__":
    sys.exit(main())
