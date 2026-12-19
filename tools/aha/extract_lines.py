"""Extract testable lines from every skill for the aha quiz.

Usage: python -I extract_lines.py <repo> <outdir>
Writes <outdir>/lines/<skill>.jsonl with {"n": i, "line": "<exact stripped text>"}.
Skips frontmatter, blank lines, headings and the References section.
"""
import glob
import json
import os
import sys

repo, out = sys.argv[1], sys.argv[2]
os.makedirs(os.path.join(out, "lines"), exist_ok=True)
total = 0
for p in sorted(glob.glob(os.path.join(repo, "skills", "*", "SKILL.md"))):
    name = os.path.basename(os.path.dirname(p))
    lines = open(p, encoding="utf-8").read().split("\n")
    end = lines.index("---", 1)
    rows, in_refs = [], False
    for ln in lines[end + 1:]:
        s = ln.strip()
        if not s:
            continue
        if s.startswith("#"):
            in_refs = s.lower().startswith("## references")
            continue
        if not in_refs:
            rows.append(s)
    with open(os.path.join(out, "lines", name + ".jsonl"), "w", encoding="utf-8", newline="\n") as f:
        for i, r in enumerate(rows, 1):
            f.write(json.dumps({"n": i, "line": r}, ensure_ascii=False) + "\n")
    print(name, len(rows))
    total += len(rows)
print("TOTAL", total)
