# Cut-list review prompt (external, Astra)

Copy `cut-candidates.md` into an empty folder, then run there:

```sh
codex exec -m gpt-6.3-astra -s read-only --skip-git-repo-check -o cut-review.md - < prompt.md > cut-review.log 2>&1
```

`prompt.md` (replace `<UE>`, `<N_TESTED>`, `<N_CANDIDATES>`):

---

We are pruning Unreal Engine `<UE>` agent skills to "aha-only" content. Criterion: a skill line stays only if a current frontier model (you, or Claude Opus) would get it wrong or miss it without the skill. Trivia both models already know must go.

Method used: every skill line became a closed-book question. You and Opus answered all `<N_TESTED>` questions blind (skills hidden). An Opus grader marked each answer correct/partial/wrong against the key. The file cut-candidates.md in this directory lists the `<N_CANDIDATES>` lines where BOTH of you answered fully correctly, grouped by skill, with ids like `skill#n`.

Your job: review the cut list. Default is CUT. Mark a line KEEP only if one of these holds:
(a) grader too lenient: a model's knowledge of this exact fact is unreliable (e.g. a version-specific number/cvar/default most models would still get wrong in practice, or the question leaked the answer);
(b) a procedure/ordering rule or trap that models know when asked but routinely skip when doing the work (be strict: only real, costly failure modes);
(c) the line is needed as context so a kept neighbouring line still makes sense (then suggest merging instead).
Do not read other files; do not search the web.

Output: a list `id | KEEP | reason (<=15 words)` for KEEP lines only, then counts (cut vs keep), then exactly one line `VERDICT: AGREE` if you accept cutting all lines not marked KEEP, else `VERDICT: DISAGREE` with why.
