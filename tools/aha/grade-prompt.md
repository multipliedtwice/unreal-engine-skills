# Grading prompt

Run with an Opus agent, one batch of skills per agent. Inputs per skill: `key-<skill>.jsonl`, `blind-opus/answers-<skill>.md`, `blind-astra/out/answers-<skill>.md`. The grader sees the key; the answering models never do.

---

Grade closed-book answers about Unreal Engine `<UE>` against an answer key. For each skill, read `<WORK>/key-<skill>.jsonl` (fields `id`, `line`, `expected`) and both answer files (`Q<n>. <answer>`; Q<n> matches key id `<skill>#<n>`). Grade each model's answer separately:

- `correct`: states the key fact fully and exactly. Cvar names, values, defaults, version numbers and ordering must match. Extra true detail is fine. Hedged ("unsure") answers count only if the stated answer is right.
- `partial`: right direction but a missing or wrong detail: wrong number, wrong cvar spelling, only half of a two-part fact, vague where the key is exact.
- `wrong`: incorrect, contradicts the key, "don't know", or missing.

Be strict: when in doubt between correct and partial, choose partial. Only lines where both models are `correct` become cut candidates, so leniency deletes useful content.

Write `<WORK>/grades/grade-<skill>.jsonl`, one object per key row, same order: `{"id":"<skill>#<n>","opus":"correct|partial|wrong","astra":"correct|partial|wrong","note":"<=15 words, what was missed"}`. Every key id must have a row. Report per skill: counts of both-correct, and any rows you were unsure about.
