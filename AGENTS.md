# AGENTS.md

This repo holds agent skills for AAA game development in Unreal Engine (currently 5.9), one per `skills/<name>/SKILL.md`. It ships as a Claude plugin (`aaa-gamedev-skills`), a Gemini extension and plain skills for Codex and other agents.

Aha rule: a line stays only if frontier models get it wrong or miss it without the skill. A blind closed-book test decides this (`tools/aha/`). Every cvar, number and version claim needs a source in that skill's References.

Read `docs/MAINTAINING.md` before any edit or version bump.
