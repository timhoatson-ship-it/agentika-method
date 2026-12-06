# Agentika Method

Thin, evidence-led agentic delivery. Let agents choose how to build; require independently obtained evidence before accepting what they built.

Successor to the Agentika Policy Harness (APH v0.5, frozen 4 September 2026) and APH Lite. It keeps their intent — approved intent, clear authority, honest evidence, current verification — and moves each discipline to the cheapest mechanism that carries it: a line of instruction, a fence, or a receipt. What cannot take one of those forms is an essay in `doctrine/`, not a component.

## Status — 6 December 2026

The completion gate is built and merged. CHG-000 landed the v0 gate: a reusable GitHub workflow, an evaluator, a runner-produced checks receipt, and acceptance G1–G13. CHG-001 followed through: the required check is `delivery-gate / evaluate` (that job's own conclusion, with no Checks API write), protected-path completeness, and contract-line hardening. This repository calls the reusable workflow from `.github/workflows/delivery-gate.yml`, pinned by commit.

The plugin has not been validated as a published marketplace install, and the Method has not yet been installed in a separate product repository. Next is that first install, one real change end to end, and calibration per `CALIBRATION.md`.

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
| `gate/` | Evaluator, reusable workflow design, `CHG-000` and `CHG-001` contracts | No |
| `ledger/` | Component ledger — what earns its place, reviewed each milestone | No |
| `doctrine/` | One page per discipline: prevents, home, what survived, how measured | No |
| `SYNTHESIS.md` | The GPT-6 conversation, synthesised | No |
| `APH-EXTRACTION.md` | APH v0.5 and APH Lite in numbers; what moves where | No |
| `CALIBRATION.md`, `SOURCES.md` | How to test the workflow; research behind it | No |

## The gate

`delivery-gate` is a reusable GitHub workflow (`.github/workflows/gate.yml`) plus a small evaluator (`gate/evaluate.py`). Repositories call it, pinned by commit; the candidate branch cannot change it because it does not live there. The required check is `delivery-gate / evaluate`. See `gate/GATE_DESIGN.md`, `gate/CHG-000-completion-gate-v0.md` and `gate/CHG-001-gate-followups.md`.

## Then

1. Install into one ordinary product repository with `/agentika-method:install`. Confirm THIN with `/agentika-method:check`.
2. Run one real change end to end. Read the report. Every row marked NOT VERIFIED is a gap in the verifier's environment, not a reason to lower the bar.
3. Seed defects per `CALIBRATION.md`; record catches and misses in `ledger/COMPONENTS.md`.
4. First ledger review after twenty changes or one milestone. Remove one thing at a time.

## Before publishing the plugin

Validate the layout against the current Claude Code plugin documentation (`.claude-plugin/plugin.json`, `agents/`, `commands/`) and test-install it locally from a marketplace entry; the manifest here has not been validated against a live install.

## Licence

MIT. See `LICENSE`.
