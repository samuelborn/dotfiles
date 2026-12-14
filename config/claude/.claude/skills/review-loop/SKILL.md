---
name: review-loop
description: Review the current changes in a loop and fix what matters for a clean merge request.
---

Repeat until the sorting agent finds nothing worth fixing:

1. Start 3 fresh `reviewer` agents.
2. Start one agent to sort their findings:
   - Keep only what our changes caused, or what is small and easy to fix. The goal is a clean merge request that's easy to review.
   - "Nothing is worth fixing" is a valid answer.
3. Fix what it kept.

Then give me a short summary of what you fixed and what you skipped.
