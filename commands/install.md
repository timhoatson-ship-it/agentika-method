---
description: Install the Agentika Method working agreement into this repository (AGENTS.md, CLAUDE.md, PROJECT.md), merging with any existing instruction files, then report what loads.
---

Install the Agentika Method instruction layer into the current repository. Do this carefully and report each step.

1. Locate the plugin's `install/` directory (it sits beside this command's `commands/` directory in the plugin root). Read `install/AGENTS.md`, `install/CLAUDE.md` and `install/PROJECT.md`.
2. For each of the three files, check whether a file with that name already exists at the repository root:
   - If it does not exist, copy it in.
   - If it exists, do not overwrite. Show the owner a merged version: keep the existing project facts, add the Method's sections, and list every existing instruction that conflicts with the working agreement (for example a rule that mandates a skill chain, a complexity threshold as a gate, or a required number of review findings). Ask before writing.
3. Draft `PROJECT.md` from the repository: real setup and check commands, how to run the application, the architectural map, enforced boundaries with what enforces them, invariants. Mark anything you could not confirm as `[unconfirmed]`. Keep it under 75 lines.
4. Look for older harness material that would reload the old workflow: `.agentic/`, `.claude/skills/`, `.agents/skills/`, `.claude/rules/`, nested `CLAUDE.md` files, `HERMES.md`, a global `~/.claude/CLAUDE.md`. List what you found and what it would add to every session. Recommend, do not delete.
5. Confirm the Codex plugin state: whether `/codex:setup` has been run, and that the review gate is not enabled.
6. Finish with the numbers: lines that will load at session start (`AGENTS.md` + `CLAUDE.md` + `PROJECT.md` + anything found in step 4), and the list of subagents available (`reviewer`, `verifier`).

Do not create skills, hooks, workflows or `.claude/settings.json` changes. Those are separate, owner-approved steps.
