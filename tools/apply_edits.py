#!/usr/bin/env python3
"""Apply saved Translation Desk edits to quotes.js, then rebuild passages.html.

Usage: python3 tools/apply_edits.py EDITS_DIR
EDITS_DIR holds one JSON file per edited passage (ArtifactData list with
out_dir, collection "edits"): {"english": ..., "published": ..., ...}; the
file name is the passage id. Prints each change. Stops if an id is unknown
or if quotes.js no longer holds the "published" text the edit was made from.
"""
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def main(edits_dir):
    path = ROOT / "quotes.js"
    src = path.read_text(encoding="utf-8")
    a, b = src.index("["), src.rindex("]") + 1
    rows = json.loads(src[a:b])
    by_id = {r[5]: r for r in rows}
    changed = 0
    for f in sorted(Path(edits_dir).rglob("*.json")):
        edit = json.loads(f.read_text(encoding="utf-8"))
        edit = edit.get("data", edit)
        pid = f.stem
        if pid not in by_id:
            sys.exit(f"Unknown passage id {pid}")
        row = by_id[pid]
        new = edit["english"].strip()
        if row[0] == new:
            continue
        if row[0] != edit.get("published"):
            sys.exit(f"{pid}: quotes.js changed since this edit was made; check by hand")
        print(f"{pid}\n  was: {row[0]}\n  now: {new}")
        row[0] = new
        changed += 1
    if changed:
        lines = ",\n".join(json.dumps(r, ensure_ascii=False) for r in rows)
        path.write_text(src[:a] + "[\n" + lines + "\n]" + src[b:], encoding="utf-8")
    print(f"{changed} passage(s) updated")
    subprocess.run([sys.executable, str(ROOT / "tools/build_passages.py")], check=True)


if __name__ == "__main__":
    main(sys.argv[1])
