# Maintaining the skills

How this set was built for UE 5.9, and how to redo it for the next engine version. Read all of it before any edit or version bump.

## Rule of the repo

A line belongs in a skill only if a current frontier model gets it wrong or misses it without the skill. Everything else is trivia and gets cut. The aha test below decides this; opinion does not.

## 1. Research rules

- Read the web with the `bsk` CLI (browser-skill) and an explicitly chosen browser. Do not swap browser tools mid-run; if bsk breaks, stop and fix it.
- Source order: official Epic docs (dev.epicgames.com) and release notes first. Then Epic Developer Community (knowledge base, Epic-staff tutorials, Inside Unreal, talks), Epic forums (staff answers, release and QFE threads), then vendor guides and studio write-ups.
- Read the release notes of every version since the last update, including upgrade notes, deprecations and the cvar reference.
- Treat advice from before the target version as stale until a current source confirms it. Defaults, maturity labels and cvar names change every release.
- Every cvar, setting name, default, number, budget and version claim needs a source URL in that skill's References.
- Cannot verify it? Cut it. Never invent a feature, cvar, setting or number.
- Label studio practice that has no Epic source as "Engineering rule (not from docs)".

## 2. Writing rules

- Layout: `skills/<kebab-name>/SKILL.md`. Frontmatter has only `name` (equal to the folder name) and `description`.
- `description`: one double-quoted line (JSON-style escaping, inner quotes as `\"`), at most 1024 chars. Topic summary first, then `Load for "...", "..."` trigger words people actually type.
- Body: caveman-terse. Fragments fine, sentences at most about 20 words. Never drop not/never/only. No decorative tables, no emoji.
- Under about 150 lines per SKILL.md.
- End each skill with `## References`, official docs first. Keep only URLs that back a line still in the skill.
- Pure pointers to another skill are allowed for routing ("PSO caches: shader-compilation-pso").
- `ue-release-overview` is the entry point and holds the routing list. Update it when a skill is added, renamed or merged.

## 3. Source review: 5 rounds

Each round checks every claim against one source tier not used before, and records fixes and cuts in `docs/review-log.md`:

1. Official docs not used in the draft.
2. Epic Developer Community (knowledge base, staff tutorials, Inside Unreal, talks).
3. Epic forums (staff answers, feedback and release threads) and Epic news.
4. Vendor guides, studio and press write-ups, Epic roadmap posts.
5. Official cross-checks: release-note upgrade and deprecation notes, cvar reference, QFE thread, issue tracker.

## 4. External review loop (Astra)

Run GPT Astra through Codex CLI in the repo, read-only with web search:

```sh
codex exec -m gpt-6.3-astra -s read-only -c tools.web_search=true --skip-git-repo-check -o review-rN.md - < prompt-rN.md > review-rN.log 2>&1
```

- Prompt: the bar (AAA team, aha-only, terse, every fact sourced), what to check (correctness with source URLs, stale advice, coverage gaps that matter, low-value lines, triggers), output `file | severity | problem | fix | source URL`, and exactly one last line `VERDICT: CONVERGED` or `VERDICT: CHANGES NEEDED`.
- From round 2 on, the prompt names the previous findings file and asks to check that each fix landed.
- Verify each finding against the source yourself before applying. Astra is wrong sometimes; log rejected findings with the reason.
- Log every round in `docs/review-log.md`. Repeat until `VERDICT: CONVERGED`.

## 5. Aha test (prune to what models miss)

Tools and prompts live in `tools/aha/`. Use a work folder outside the repo, or `.cache/aha/` (gitignored). Never commit quiz files, answers or grades.

1. Extract lines: `python -I tools/aha/extract_lines.py . <WORK>` writes `<WORK>/lines/<skill>.jsonl`.
2. Generate the quiz with `tools/aha/quiz-prompt.md` (one question per line, closed-book, no leaks). Validate: `python -I tools/aha/check_quiz.py <WORK>`. Fix every problem, including flagged leaks.
3. Blind answers, skills hidden (`tools/aha/blind-answer-prompt.md`):
   - Move this repo's skills out of `~/.agents/skills` and `~/.claude/skills`, and do not load the plugin skills. Restore them afterwards.
   - Claude Opus: fresh agents given only the questions files.
   - GPT Astra: `tools/aha/run-astra.sh <dir-with-questions> <UE version>`.
4. Grade with an Opus agent and `tools/aha/grade-prompt.md`: `correct` (full and exact), `partial` (right direction, a detail missing or wrong), `wrong`. Strict: doubt between correct and partial means partial.
5. Build the cut list: `python -I tools/aha/merge_grades.py <WORK>` writes `cut-candidates.md`. A line is a candidate only if both models are `correct`.
6. External cut review with `tools/aha/cut-review-prompt.md`. Default is CUT. Astra marks KEEP only for:
   - (a) grader too lenient or the question leaked the answer;
   - (b) a costly procedure, ordering rule or trap that models know when asked but skip in real work;
   - (c) context a kept neighbour needs (prefer a merge).
   Save the output as `<WORK>/cut-review.md`; it must end with `VERDICT: AGREE`.
7. Apply: `python -I tools/aha/apply_cut.py <WORK> .`. It deletes the agreed lines and empty headings and prints before/after counts.
8. Hand cleanup, reviewed with `git diff`: fix orphaned context by merging or restoring the smallest fragment (never a new fact), renumber lists, prune References, trim descriptions to topics still covered.
9. A skill below about 10 content lines: merge it into the closest skill and update names, cross-references and the routing list in `ue-release-overview`.
10. Log "Aha prune (vX.Y.Z)" in `docs/review-log.md` with per-skill before/after counts. Keep counts and history out of the README and manifests: they live only in `docs/review-log.md` and the GitHub release notes. The README says why the set is worth installing (the problem, what makes it different, one verified example), not what was done. Each README skill-list entry links its file: `- [`name`](skills/name/SKILL.md): one-liner`.

Re-run the aha test on every version bump and for every new model generation. Newer models know more, so more lines become trivia.

## 6. Packaging and release

1. Bump `version` in `.claude-plugin/plugin.json`, root `plugin.json` and `gemini-extension.json`. Update descriptions in those files and in `.claude-plugin/marketplace.json` if the numbers changed.
2. YAML check: every SKILL.md frontmatter parses with a YAML parser (e.g. PyYAML `safe_load`), `name` equals the folder name, and the only keys are `name` and `description`.
3. Regenerate `REFERENCES.md` from every skill's References section (grouped by skill, official docs first).
4. `claude plugin validate .` must pass.
5. Commit on `main`, tag `vX.Y.Z`, publish a GitHub release with the changelog (`gh release create vX.Y.Z`).
6. Reinstall to verify:
   - Claude: `claude plugin marketplace update aaa-gamedev-skills`, then `claude plugin install aaa-gamedev-skills@aaa-gamedev-skills`.
   - Codex: copy `skills/*` into `~/.agents/skills/`.

## 7. Naming

- No engine version in skill, folder, plugin or repo names. The version lives in descriptions and text, so names survive bumps (`ue-release-overview`, not `ue-5-9-release-overview`).
- Keep third-party brand names out of the plugin name: the Anthropic plugin directory holds brand names. That is why the plugin is `aaa-gamedev-skills`.

## 8. Pitfalls

- Repo on another drive (e.g. `E:`) can fail git's ownership check. Use a one-off `git -c safe.directory=<repo> ...`; do not change global git config.
- YAML: an unquoted description with `: ` breaks the frontmatter. Always double-quote descriptions.
- Codex skill path changed: it reads `~/.agents/skills` (user) and `.agents/skills` (repo), not older paths.
- Memory pressure can kill long jobs (quiz runs, Codex loops). Check free RAM and commit before each heavy step. Make runs resumable (`run-astra.sh` skips finished skills) and resume after a failure instead of restarting.
- Restore the hidden skills after the blind run, or later sessions run without them.
