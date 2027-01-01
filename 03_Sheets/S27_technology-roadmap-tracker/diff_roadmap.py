"""Diff two roadmap.json versions (S27 SPEC section 5 step 6): what a refinement pass reads first.

    python diff_roadmap.py OLD.json [NEW.json]      (NEW defaults to the roadmap.json in this folder)
    python diff_roadmap.py --git REV [NEW.json]     (OLD is the committed roadmap.json at git revision REV)

Exit status 0 when nothing changed, 1 when rows were added, removed or changed, 2 on a usage error.
"""
import json
import os
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import s27_roadmap as R  # noqa: E402


def main(argv):
    if len(argv) < 2:
        print(__doc__)
        return 2
    if argv[1] == "--git":
        if len(argv) < 3:
            print(__doc__)
            return 2
        rel = os.path.relpath(R.ROADMAP_JSON, R.ROOT).replace("\\", "/")
        txt = subprocess.run(["git", "show", f"{argv[2]}:{rel}"], cwd=R.ROOT, capture_output=True, text=True,
                             encoding="utf8", check=True).stdout
        old = json.loads(txt)
        new = R.load_register(argv[3] if len(argv) > 3 else None)
    else:
        old = R.load_register(argv[1])
        new = R.load_register(argv[2] if len(argv) > 2 else None)
    d = R.diff(old, new)
    sys.stdout.write(R.render_diff(d))
    return 1 if (d["added"] or d["removed"] or d["changed"]) else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
