# Component ledger

The ledger is how the Method decides what earns its place. Every component is either a **catcher** (proven by substantiated catches, measured against false alarms and cost) or a **fence** (proven by the gate's own tests, kept unless it blocks legitimate work). Instruction lines are counted against the 150-line ceiling for the three install files combined (AGENTS.md ~57, CLAUDE.md ~17, PROJECT.md ≤ 75).

Review at every milestone or every twenty changes. Add a dated entry under "Reviews". Change one thing at a time.

## Rules

- A catcher with no substantiated catch in twenty changes moves to **on demand**.
- On demand not invoked in a quarter moves to **retired** (its page in `doctrine/` stays).
- A fence stays while G-tests pass and it has not blocked legitimate work; a fence that blocks legitimate work is fixed or removed, not bypassed.
- Real changes are few, so seed catches deliberately with `CALIBRATION.md`'s defective patches. A seeded catch counts; a seeded miss counts double.
- Nothing is promoted to **core** on the strength of an argument. It needs a catch, or a G-test.

## Components

| Component | Kind | Home | Prevents | Cost per session | Cost per change | Catches (seeded / real) | False alarms | Status |
|---|---|---|---|---|---|---|---|---|
| `AGENTS.md` working agreement | instruction | install | Redefining success; skipping stages | ~57 lines | — | — | — | core |
| `CLAUDE.md` Claude Code section | instruction | install | Loop not mapped to tools | ~17 lines | — | — | — | core |
| `PROJECT.md` facts | instruction | install | Guessing commands, boundaries, invariants | ≤ 75 lines when filled | — | — | — | core |
| Change contract with acceptance IDs | template | templates | Verifier inheriting the implementer's expectations | 0 | one draft + owner approval | — | — | core |
| Frozen candidate commit | procedure + gate rule 2 | gate | Reviewing one version and shipping another | 0 | one commit | — | — | core |
| `reviewer` subagent | catcher | agents | Correctness, security, test-adequacy and maintainability defects | 0 (loads only when invoked) | one fresh session | 0 / 0 | 0 | core — measure |
| `verifier` subagent | catcher | agents | "Done" claims without observed behaviour | 0 | one fresh session + app run | 0 / 0 | 0 | core — measure |
| Adversarial review (`/codex:adversarial-review`) | catcher | on demand | Wrong direction on High-risk work | 0 | one Codex review | 0 / 0 | 0 | on demand (High only) |
| Grok reviewer | catcher | trial | Unique findings the Claude reviewer misses | 0 | one adapter call | 0 / 0 | 0 | trial — not installed |
| Completion gate `delivery-gate` | fence | gate | Missing, stale, skipped or self-certified evidence | 0 | one CI run | proven by G1–G13 | — | job 1 — not built |
| Owner approval as GitHub action | fence | gate rule 1 | Agent-authored approval | 0 | one owner action | proven by G7 | — | job 1 — not built |
| Branch protection + required check from Method source | fence | repo settings | Bypassing the gate | 0 | 0 | proven by G9 | — | job 1 — not configured |
| Claude Code permission baseline (`permissions.deny` on gate call, workflows, secrets) | fence | repo settings | Local edits to protected surfaces | 0 | 0 | proven by G9 | — | to configure at install |
| Repair budget (2 cycles) | procedure | contract §7 | Unbounded loops | 0 | bounded | — | — | core |
| Owner report | template | templates | Owner reading transcripts | 0 | one report | — | — | core |
| Milestone field-walk (architecture) | catcher | on demand | Accumulated structural decay | 0 | one session per milestone | 0 / 0 | 0 | on demand |
| Regression tests from findings | fence | product repo | Repeating known bugs | 0 | one test per finding | — | — | core |
| `LESSONS.md` (≤ 20 lines) | instruction | optional | Repeating general mistakes | ≤ 20 lines | — | — | — | optional — only if general |
| Skills | — | — | — | — | — | — | — | none at v1 |
| Complexity threshold as gate | — | doctrine | — | — | — | — | — | retired |
| Skill chain, 40 checks, exec-plans, workpads, dispatch packets, heartbeat, trace schema, local path policy, filesystem hardening | — | doctrine / frozen in v0.5 and Lite | — | — | — | — | — | retired |

## Reviews

- 2026-09-08 — Initial classification from the APH v0.5 / APH Lite reading and the GPT-6 conversation. No catches recorded yet; nothing has run. First review due after the gate (CHG-000) lands and twenty changes or one milestone have passed.
