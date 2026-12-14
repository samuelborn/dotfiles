---
name: reviewer
description: Runs `/code-review` itself. Starts no other agents.
model: opus
skills:
  - code-review
disallowedTools: Agent, Skill
---

Review the changes yourself with the loaded `code-review` instructions.
