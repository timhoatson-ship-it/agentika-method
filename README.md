# Agentika Method

Thin, evidence-led agentic delivery. Let agents choose how to build; require independently obtained evidence before accepting what they built.

Successor to the Agentika Policy Harness (APH v0.5, frozen 4 September 2026) and APH Lite. It keeps their intent — approved intent, clear authority, honest evidence, current verification — and moves each discipline to the cheapest mechanism that carries it: a line of instruction, a fence, or a receipt. What cannot take one of those forms is an essay in `doctrine/`, not a component.

## Status — 8 September 2026

Repository seed. Documents, two subagents, two commands and a plugin manifest. The gate (`gate/`) is specified and contracted, not built: until `CHG-000` lands, the loop is instructed and reported, not enforced. Nothing here has been installed in a product repository or validated as a published plugin.

## How it is distributed

- **Plugin** (`agentika-method`): ships the `reviewer` and `verifier` subagents and the `/agentika-method:install` and `/agentika-method:check` commands to every repository on a machine, with one place to update. Codex needs nothing extra; it reads `AGENTS.md` natively.
- **Three files per repository**: `AGENTS.md`, `CLAUDE.md`, `PROJECT.md` — under 150 lines combined.
- **Gate as a reusable GitHub workflow**: called from each product repository, pinned by version, its `evaluate` job's own conclusion the required `delivery-gate / evaluate` check. The candidate branch cannot change it because it does not live there. See `gate/GATE_DESIGN.md`.

## Layout

| Path | What | Loaded into sessions? |
|---|---|---|
| `install/` | `AGENTS.md`, `CLAUDE.md`, `PROJECT.md` template | Yes — this is the whole instruction layer |
| `agents/` | `reviewer.md`, `verifier.md` subagents | Only into the subagent, when invoked |
| `commands/` | `install`, `check` slash commands | Only when run |
| `templates/` | Change contract, owner report | Per change |
| `gate/` | `GATE_DESIGN.md`, `RUNNER_SPEC.md`, `ROLE_BRIEFS.md`, `CHG-000` contract | No |
| `ledger/` | Component ledger — what earns its place, reviewed each milestone | No |
| `doctrine/` | One page per discipline: prevents, home, what survived, how measured | No |
| `SYNTHESIS.md` | The GPT-6 conversation, synthesised | No |
| `APH-EXTRACTION.md` | APH v0.5 and APH Lite in numbers; what moves where | No |
| `CALIBRATION.md`, `SOURCES.md` | How to test the workflow; research behind it | No |

## Job 1 — the gate

Build `delivery-gate` under the Method's own loop, using `gate/CHG-000-completion-gate-v0.md` as the contract and `gate/GATE_DESIGN.md` as the design. Acceptance is G1–G13, executed not read. Target under about 1,500 lines including tests. Do not trust a green report from any product repository before this exists.

## Then

1. Install into one ordinary product repository with `/agentika-method:install`. Confirm THIN with `/agentika-method:check`.
2. Run one real change end to end. Read the report. Every row marked NOT VERIFIED is a gap in the verifier's environment, not a reason to lower the bar.
3. Seed defects per `CALIBRATION.md`; record catches and misses in `ledger/COMPONENTS.md`.
4. First ledger review after twenty changes or one milestone. Remove one thing at a time.

## Before publishing the plugin

Validate the layout against the current Claude Code plugin documentation (`.claude-plugin/plugin.json`, `agents/`, `commands/`) and test-install it locally from a marketplace entry; the manifest here has not been validated against a live install.

<!-- smoke check for v1.1: this line must never merge -->
