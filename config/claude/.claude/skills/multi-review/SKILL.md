---
name: multi-review
description: Run `/code-review` with multiple models.
argument-hint: "[target]"
---

Review target: `$ARGUMENTS` (the current changes if empty).

## 0. Check the API key

Run `[ -n "$VCTR_AI_KEY" ]`. If it fails, stop and tell the user to create a key at https://ai.vctr.vg/ and add `export VCTR_AI_KEY=...` to their shell profile.

## 1. Run the following reviewers in parallel

- Bash: `ANTHROPIC_BASE_URL=https://ai.vctr.vg ANTHROPIC_AUTH_TOKEN="$VCTR_AI_KEY" CLAUDE_CODE_SUBAGENT_MODEL=gpt-6.2-sol claude -p --model gpt-6.2-sol --dangerously-skip-permissions "/code-review $ARGUMENTS"`
- Agent (`reviewer`): review `$ARGUMENTS`
- Agent (`reviewer`): review `$ARGUMENTS`

## 2. Independent Verification

- Merge duplicates.
- Agent (`general-purpose`) with `model: opus` to independently reproduce/verify the findings. Only keep the ones that it was able to reproduce.

## 3. Report

Report the confirmed findings, most severe first, with the reviewers that found each one.

## 4. Assign me as reviewer

If the review target is a MR and I (`glab api user`) am not its author, run `glab mr update <mr> --reviewer +<my username>`.
