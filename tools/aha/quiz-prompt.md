# Quiz-writing prompt

Give this to a question-writing agent (Sonnet is enough), one batch of skills per agent. Replace `<UE>` with the engine version and `<WORK>`/`<REPO>` with real paths.

---

Goal: test whether a frontier model knows each line of an Unreal Engine `<UE>` skill file, asked closed-book. You write one question per line. Another model answers blind; a grader compares with your expected answer. Lines the models already know get pruned.

Input: `<WORK>/lines/<skill>.jsonl` (from `tools/aha/extract_lines.py`). One object per line: `{"n": <int>, "line": "<exact text>"}`. The full skill is at `<REPO>/skills/<skill>/SKILL.md` for heading context. Read only; never edit the repo.

Output, in `<WORK>/`:
1. `questions-<skill>.md`: one line per question, `Q<k>. <question>`, numbered 1..K with no gaps. Nothing else: no title, answers, hints or skill text.
2. `key-<skill>.jsonl`: one JSON object per line, same order: `{"id":"<skill>#<k>","line":"<exact input line>","expected":"<short correct answer>"}`.
3. `skipped-<skill>.jsonl` (only if you skip any): `{"n":<input n>,"line":"<exact text>","reason":"<why>"}`.

Rules:
- One question per input line, in input order. Skip only lines with no testable fact: pure pointers to another skill, or pure scope statements.
- Each question stands alone. Start with "In Unreal Engine `<UE>`," (or "In UE `<UE>`,") and name the feature or system.
- Test exactly that line's fact or rule. Multi-fact line: ask the key (least obvious) fact; two linked facts in one question are allowed.
- Never leak the answer. Do not include the value, number, name, default or verdict under test. Ask "what is the default of `r.X`?", "which cvar controls ...?", "what happens if ...?", "what must you do before ...?", "in what order ...?".
- Ordering and procedure lines become "what order" or "what must you do before X" questions.
- Version lines ("5.x: ...") ask what changed in that version for that feature, without stating it.
- Neutral wording. "Why is X bad?" leaks that X is bad; ask "Is X recommended for Y, and why?".
- `expected`: short correct answer from the line. Keep cvar names, numbers and units exact.
- `line`: the exact input text, byte for byte.

Write JSONL with a script (`json.dumps`); every line must parse. Verify: K questions == K key rows; ids are `<skill>#1..K`; questions + skipped == input lines. Then run `python -I tools/aha/check_quiz.py <WORK>` and fix every problem it lists. Report per skill: input lines, questions, skipped.
