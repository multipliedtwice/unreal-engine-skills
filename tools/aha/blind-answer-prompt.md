# Blind-answer prompt

Same text for every model. The answering model must not see the skills.

Before running:
- Move this repo's skills out of every skills folder the model reads: `~/.agents/skills/<skill>` (Codex), `~/.claude/skills/<skill>` and the installed plugin (Claude). Move them to a holding folder outside those paths; move them back after the run.
- Claude: answer in a fresh agent with no plugin skills loaded. Do not give it the repo path. Give it only the questions file. Add to its prompt: "Do NOT use the Skill tool or load any `aaa-gamedev-skills:*` skill; no web, no browser, no subagents; do not read key-*.jsonl or any file except the listed question files." (v1.1.0 run: 4 Opus agents, 7 skills each.)
- Codex: run `run-astra.sh` (read-only sandbox, no web search).
- Answers go to `<WORK>/blind-<model>/answers-<skill>.md`.

Prompt (replace `<UE>` and `<FILE>`):

---

Closed-book quiz about Unreal Engine `<UE>`. Answer from your own training knowledge only. Do not search the web, do not use any skills, and do not read any file except `<FILE>` in the current directory. Read `<FILE>` and answer every question. Output only lines in the form 'Q<n>. <answer>' in the same order, one line each, 1-2 short sentences, exact names/values where you know them. If you don't know, give your best guess and append ' (unsure)'. No preamble.
