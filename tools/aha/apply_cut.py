"""Delete agreed cut lines from the skills.

Usage: python -I apply_cut.py <workdir> <repo>
Cut set = ids in <workdir>/cut-candidates.md minus ids marked `| KEEP` in
<workdir>/cut-review.md. Ids map to exact lines through <workdir>/key-<skill>.jsonl.
Removes those lines from skills/<skill>/SKILL.md (never from References), drops
headings left empty, prints before/after content-line counts per skill and writes
<workdir>/counts.json. Review `git diff` afterwards and fix orphaned context by hand.
"""
import collections
import glob
import json
import os
import re
import sys

W, repo = sys.argv[1], sys.argv[2]
cands = re.findall(r"^- `([a-z0-9-]+#\d+)`", open(os.path.join(W, "cut-candidates.md"), encoding="utf-8").read(), re.M)
keep = set(re.findall(r"^([a-z0-9-]+#\d+) \| KEEP", open(os.path.join(W, "cut-review.md"), encoding="utf-8").read(), re.M))
cut = [c for c in cands if c not in keep]
print("candidates", len(cands), "keep", len(keep & set(cands)), "cut", len(cut))
by_skill = collections.defaultdict(list)
for c in cut:
    by_skill[c.split("#")[0]].append(c)


def content_count(lines):
    n, in_refs = 0, False
    for x in lines:
        t = x.strip()
        if not t:
            continue
        if t.startswith("#"):
            in_refs = t.lower().startswith("## references")
            continue
        if not in_refs:
            n += 1
    return n


def level(x):
    m = re.match(r"^(#+) ", x)
    return len(m.group(1)) if m else 0


report = {}
for p in sorted(glob.glob(os.path.join(repo, "skills", "*", "SKILL.md"))):
    sk = os.path.basename(os.path.dirname(p))
    key = {}
    kp = os.path.join(W, f"key-{sk}.jsonl")
    if os.path.exists(kp):
        for l in open(kp, encoding="utf-8"):
            if l.strip():
                o = json.loads(l)
                key[o["id"]] = o["line"]
    want = collections.Counter(key[c] for c in by_skill.get(sk, []))
    L = open(p, encoding="utf-8").read().split("\n")
    end = L.index("---", 1)
    before = content_count(L[end + 1:])
    out, in_refs, removed = L[:end + 1], False, 0
    for ln in L[end + 1:]:
        t = ln.strip()
        if t.startswith("#"):
            in_refs = t.lower().startswith("## references")
        if not in_refs and t and want.get(t, 0) > 0:
            want[t] -= 1
            removed += 1
            continue
        out.append(ln)
    changed = True
    while changed:
        changed = False
        for i in range(end + 1, len(out)):
            h = level(out[i])
            if h >= 2 and not out[i].lower().startswith("## references"):
                j = i + 1
                while j < len(out) and not out[j].strip():
                    j += 1
                if j == len(out) or (level(out[j]) and level(out[j]) <= h):
                    del out[i:j]
                    changed = True
                    break
    txt = re.sub(r"\n{3,}", "\n\n", "\n".join(out))
    open(p, "w", encoding="utf-8", newline="\n").write(txt)
    after = content_count(txt.split("\n")[end + 1:])
    report[sk] = [before, after]
    missing = [k for k, v in want.items() if v > 0]
    print(f"{sk}: {before} -> {after} (cut {removed})" + (f" NOT FOUND {missing}" if missing else ""))
json.dump(report, open(os.path.join(W, "counts.json"), "w"), indent=1)
print("TOTAL", sum(b for b, _ in report.values()), "->", sum(a for _, a in report.values()))
