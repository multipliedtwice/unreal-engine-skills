#!/usr/bin/env bash
# Blind closed-book answers from GPT Astra via Codex CLI.
# Usage: run-astra.sh <dir-with-questions-*.md> [ue-version] [model]
# Writes <dir>/out/answers-<skill>.md and out/log-<skill>.txt. Re-running skips finished skills.
# Before running: move this repo's skills out of ~/.agents/skills (see blind-answer-prompt.md).
set -u
DIR=${1:?questions dir}
UE=${2:-5.9}
MODEL=${3:-gpt-6.3-astra}
cd "$DIR" || exit 1
mkdir -p out
for f in questions-*.md; do
  s=${f#questions-}; s=${s%.md}
  [ -s "out/answers-$s.md" ] && continue
  printf '%s\n' "Closed-book quiz about Unreal Engine $UE. Answer from your own training knowledge only. Do not search the web, do not use any skills, and do not read any file except $f in the current directory. Read $f and answer every question. Output only lines in the form 'Q<n>. <answer>' in the same order, one line each, 1-2 short sentences, exact names/values where you know them. If you don't know, give your best guess and append ' (unsure)'. No preamble." \
    | codex exec -m "$MODEL" -s read-only --skip-git-repo-check -o "out/answers-$s.md" - > "out/log-$s.txt" 2>&1
  echo "$s $(grep -c '^Q[0-9]' "out/answers-$s.md" 2>/dev/null)"
done
echo DONE
