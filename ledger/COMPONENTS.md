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
| `reviewer` subagent | catcher | agents | Correctness, security, test-adequacy and maintainability defects | 0 (loads only when invoked) | one fresh session | 0 / 4 Blockers (CHG-000) | 0 | core |
| `verifier` subagent | catcher | agents | "Done" claims without observed behaviour | 0 | one fresh session + app run | 0 / 1 (CHG-000 real-Docker mountpoint) | 0 | core |
| Adversarial review (`/codex:adversarial-review`, or a fresh Opus session with the bypass brief) | catcher | on demand | Wrong direction on High-risk work | 0 | one review | 0 / 12+ (CHG-000) | 0 | on demand (High only) — earned its place |
| Grok reviewer | catcher | trial | Unique findings the Claude reviewer misses | 0 | one adapter call | 0 / 0 | 0 | trial — not installed |
| Completion gate `delivery-gate / evaluate` | fence | gate | Missing, stale, skipped or self-certified evidence | 0 | one CI run | G1–G13 executed locally 6×; G2, G6, G9 observed live on PR #2 | — | built (CHG-000, PR #2) — awaiting owner acceptance and branch protection |
| Owner approval as GitHub action | fence | gate rule 1 | Agent-authored approval | 0 | one owner action | G7 executed; live approval on issue #1 read by the gate | — | built; agent still uses the owner's credentials (v1: separate identity) |
| Branch protection + required check from Method source | fence | repo settings | Bypassing the gate | 0 | 0 | G9 executed; caller substitution is protection-only (A4) | — | not configured — owner's action, settings in PR #2 |
| Claude Code permission baseline (`permissions.deny` on gate call, workflows, secrets) | fence | repo settings | Local edits to protected surfaces | 0 | 0 | proven by G9 | — | to configure at install |
| Repair budget (2 cycles) | procedure | contract §7 | Unbounded loops | 0 | bounded | — | — | core |
| Owner report | template | templates | Owner reading transcripts | 0 | one report | — | — | core |
| Milestone field-walk (architecture) | catcher | on demand | Accumulated structural decay | 0 | one session per milestone | 0 / 0 | 0 | on demand |
| Regression tests from findings | fence | product repo | Repeating known bugs | 0 | one test per finding | — | — | core |
| `LESSONS.md` (≤ 20 lines) | instruction | optional | Repeating general mistakes | ≤ 20 lines | — | — | — | optional — only if general |
| Skills | — | — | — | — | — | — | — | none at v1 |
| Complexity threshold as gate | — | doctrine | — | — | — | — | — | retired |
| Skill chain, 40 checks, exec-plans, workpads, dispatch packets, heartbeat, trace schema, local path policy, filesystem hardening | — | doctrine / frozen in v0.5 and Lite | — | — | — | — | — | retired |

## Change log

| Change | Candidates | Findings by stage (raised → substantiated / false alarms) | Repair cycles | Usage |
|---|---|---|---|---|
| CHG-000 Completion gate v0, 2026-09-08 → 2026-09-10 | b9e748b → e17716c → e5efd1b → 260f8db → 6a372c6 → 1cc37f7 | **Reviewer** (Claude, 6 fresh sessions: Fable ×2, Opus ×4): Blockers 4 raised → 4 substantiated (caller-set mode; Docker mountpoint; edited receipt with rewritten commit; none on the last two rounds); Concerns 14, Optionals 24; false alarms 0. **Verifier** (Claude, 6 fresh sessions): G1–G13 executed every round, all PASS; 1 FAIL row raised → substantiated (real-Docker mountpoint); found the Linux-permission gap only by inference, confirmed by the orchestrator on a named volume; false alarms 0. **Adversarial** (Codex ×2, Opus ×3): 7 + 7 + 10 + 11 + 10 (no Blockers; residuals recorded) raised; substantiated and closed in code: comment editing, approval timing, symlink mount, artifact by name, missing triggers, label freshness (partial), collaborator-set mode, silent drop of edited receipts, single omnibus test, fence/comment stripping, case-only paths, unprotected plugin sources; protection-only (A4): caller substitution; design limits recorded: candidate-controlled tests, label not bindable to a commit; false alarms 1 (Codex claimed `github.job_workflow_sha` was wrong in the brief — it was, so Codex was right; counted as 0 against Codex, 1 against the orchestrator's brief). **Implementer** handoffs 6 (Codex ×3, Sonnet ×3); every repair introduced ≥1 defect caught by the next independent stage (mountpoint, Linux permissions, silent-drop rule, fence stripper). | 6 (2 in contract; cycles 3–6 authorised by the owner in the orchestration chat on 2026-09-10 and quoted in the PR #2 report; no GitHub comment, by the owner's stated preference) | Claude subagent tokens ≈ 2.9 M over 23 runs; Codex usage not exposed; ≈ 6 h agent wall-clock over 3 days |

Notes for the first ledger review: every catcher caught something no other stage caught; cross-vendor adversarial review (Codex) found two bypasses same-vendor review did not, and Opus adversarial review later found three that Codex did not. The verifier's "executed, not read" rule caught a defect the mocked test suite could not. The 1,500-line target was exceeded by about 15 per cent in code and tests; the reviewer's judgement is that 100–150 lines defend things GitHub could defend (label freshness, container plumbing).

## Reviews

- 2026-09-08 — Initial classification from the APH v0.5 / APH Lite reading and the GPT-6 conversation. No catches recorded yet; nothing has run. First review due after the gate (CHG-000) lands and twenty changes or one milestone have passed.
