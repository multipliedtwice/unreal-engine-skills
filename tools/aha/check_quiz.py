"""Validate generated quiz files against the extracted lines.

Usage: python -I check_quiz.py <workdir>
Expects <workdir>/lines/<skill>.jsonl plus questions-<skill>.md, key-<skill>.jsonl
and optional skipped-<skill>.jsonl in <workdir>.
Checks numbering, question/key counts, ids, non-empty expected answers, exact line
coverage (keys + skipped == lines) and flags possible answer leaks.
"""
import glob
import json
import os
import re
import sys

Q = sys.argv[1]
VERSIONISH = {"5", "6", "7", "8", "9", "0", "1"}
tot_q = tot_s = 0
problems = []
for lp in sorted(glob.glob(os.path.join(Q, "lines", "*.jsonl"))):
    sk = os.path.basename(lp)[:-6]
    lines = [json.loads(l) for l in open(lp, encoding="utf-8") if l.strip()]
    qp, kp, sp = [os.path.join(Q, f"{t}-{sk}.{e}") for t, e in
                  (("questions", "md"), ("key", "jsonl"), ("skipped", "jsonl"))]
    if not (os.path.exists(qp) and os.path.exists(kp)):
        print(f"{sk}: MISSING")
        problems.append(f"{sk}: missing questions or key")
        continue
    qs = [l for l in open(qp, encoding="utf-8").read().split("\n") if l.strip()]
    try:
        keys = [json.loads(l) for l in open(kp, encoding="utf-8") if l.strip()]
    except Exception as e:  # noqa: BLE001
        problems.append(f"{sk}: key json {e}")
        continue
    skips = [json.loads(l) for l in open(sp, encoding="utf-8") if l.strip()] if os.path.exists(sp) else []
    for i, q in enumerate(qs, 1):
        if not re.match(rf"^Q{i}\. \S", q):
            problems.append(f"{sk}: bad question line {i}: {q[:60]}")
    if len(qs) != len(keys):
        problems.append(f"{sk}: {len(qs)} questions vs {len(keys)} keys")
    for i, k in enumerate(keys, 1):
        if k.get("id") != f"{sk}#{i}":
            problems.append(f"{sk}: id {k.get('id')} at row {i}")
        if not k.get("expected"):
            problems.append(f"{sk}#{i}: empty expected")
    src = [l["line"] for l in lines]
    used = [k.get("line") for k in keys] + [s.get("line") for s in skips]
    if sorted(used) != sorted(src):
        miss, extra = set(src) - set(used), set(used) - set(src)
        problems.append(f"{sk}: line mismatch, missing {len(miss)} extra {len(extra)}")
    for q, k in zip(qs, keys):
        tok = r"`[^`]+`|\b\d+(?:\.\d+)?\b"
        toks = set(re.findall(tok, k.get("expected", "")))
        leak = {t for t in toks & set(re.findall(tok, q))
                if t not in VERSIONISH and not re.fullmatch(r"\d\.\d+", t)}
        if leak and len(leak) == len(toks):
            problems.append(f"{k['id']} possible leak {sorted(leak)[:3]}")
    print(f"{sk}: lines {len(lines)} questions {len(qs)} skipped {len(skips)}")
    tot_q += len(qs)
    tot_s += len(skips)
print("TOTAL questions", tot_q, "skipped", tot_s)
print("PROBLEMS", len(problems))
for p in problems:
    print(" ", p)
