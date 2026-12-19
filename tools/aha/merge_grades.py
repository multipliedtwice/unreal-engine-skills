"""Build the cut-candidate list from grades.

Usage: python -I merge_grades.py <workdir>
Reads <workdir>/grades/grade-<skill>.jsonl ({"id","opus","astra","note"}) and
<workdir>/key-<skill>.jsonl. A line is a cut candidate only when BOTH models are
"correct". Writes <workdir>/cut-candidates.md and prints grade tallies.
"""
import collections
import glob
import json
import os
import sys

W = sys.argv[1]
tally = collections.Counter()
out, total_cut, total_q = [], 0, 0
for gp in sorted(glob.glob(os.path.join(W, "grades", "grade-*.jsonl"))):
    sk = os.path.basename(gp)[len("grade-"):-len(".jsonl")]
    key = {}
    for l in open(os.path.join(W, f"key-{sk}.jsonl"), encoding="utf-8"):
        if l.strip():
            o = json.loads(l)
            key[o["id"]] = o["line"]
    grades = [json.loads(l) for l in open(gp, encoding="utf-8") if l.strip()]
    missing = set(key) - {g["id"] for g in grades}
    if missing:
        sys.exit(f"{sk}: {len(missing)} quiz ids have no grade, e.g. {sorted(missing)[:3]}")
    cut = []
    for g in grades:
        tally[(g["opus"], g["astra"])] += 1
        if g["opus"] == "correct" and g["astra"] == "correct":
            cut.append(g["id"])
    total_cut += len(cut)
    total_q += len(grades)
    out.append(f"## {sk} ({len(cut)}/{len(grades)})")
    for i in cut:
        text = key[i][2:] if key[i].startswith("- ") else key[i]
        out.append(f"- `{i}` - {text}")
    out.append("")
header = [f"# Cut candidates: {total_cut} of {total_q} lines answered correctly by both models", ""]
open(os.path.join(W, "cut-candidates.md"), "w", encoding="utf-8", newline="\n").write("\n".join(header + out))
for k, v in sorted(tally.items(), key=lambda kv: -kv[1]):
    print(f"opus={k[0]} astra={k[1]}: {v}")
print("cut candidates", total_cut, "of", total_q)
