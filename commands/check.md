---
description: Report what instruction files and subagents load in this repository, flag anything that would reload an old harness, and show the instruction-layer line count against the 150-line ceiling.
---

Audit the instruction layer of the current repository and report, without changing anything:

1. Which of `AGENTS.md`, `CLAUDE.md`, `.claude/CLAUDE.md`, `CLAUDE.local.md`, `PROJECT.md` exist at the root, with line counts, and whether `CLAUDE.md` imports `AGENTS.md`.
2. Nested `CLAUDE.md` files, `.claude/rules/*.md`, `.claude/skills/`, `.agents/skills/`, `.agentic/`, `HERMES.md`, and any `@` imports — with line counts and a one-line note on what each would add to a session.
3. The total lines that load at session start, against the Method ceiling of 150 for the three install files combined. If over, name the largest contributors.
4. Subagents available (`/agents` equivalent): confirm `reviewer` and `verifier` are present, and list any others.
5. Codex plugin: installed or not; review gate enabled or not (it should not be).
6. Whether the repository calls the Method gate workflow (`.github/workflows/*.yml` containing `agentika-method/.github/workflows/gate.yml`) and, if so, the pinned version.

End with one line: THIN (under ceiling, no old harness material loading) or NOT THIN (with the reason).
