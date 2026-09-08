# From APH to Agentika Method — what the repositories say, and what moves

Read on 8 September 2026 from `timhoatson-ship-it/agentika-policy-harness-v0.5` (frozen 4 September) and `timhoatson-ship-it/aph-lite` (activation alpha 0.3.0a0), plus `factory-loop` as a real repository with APH installed and `cleanclaudedev` (April 2026) as the earliest precursor.

## 1. APH v0.5 in numbers

| Surface | Size |
|---|---|
| `AGENTS.md` / `CLAUDE.md` / `HERMES.md` | 157 / 72 / 58 lines. `AGENTS.md` routes non-trivial work into `$agentic-software-delivery` → `$disciplined-ai-coding` → six specialist skills, and tells the agent to read seven more files before work that may touch architecture, security, prompts or verification |
| `.agentic/*.md` | 2,109 lines (TRACE_SCHEMA 617, QUALITY_SCORING 337, EVALS 233, MUTATION_SCHEMA 179, DECISIONS 155, SANDBOX_POLICY 134, PROMPTING 123, THREAT_MODEL 95, CONSTRAINTS 73, SEMANTIC_STABILITY 72, WORKFLOW 67) |
| `.agentic/checks/` | 40 check documents, 2,817 lines |
| Skills | 18, each duplicated across `skills/`, `.claude/skills/` and `.agents/skills/` (~950 lines per copy) |
| Code | 113 Python files, 70,423 lines; 159 test files; 53 docs; two CI workflows |
| Installed in a product repo (`factory-loop`) | 1,158 lines of `AGENTS`/`CLAUDE`/`.agentic` markdown, 22 checks, 18 skills, ~18,000 lines of harness Python in `scripts/` and `tools/`, 48 eval files, plus `traces/`, `proof/`, `runtime/`, `workpads/`, `dispatch/` and `exec-plans/` directories |

What its enforcement actually checked: a pre-commit hook, a CI job and a SessionStart hook sharing one `HARNESS_ENFORCEMENT` mode (warn / fail / off), running a verifier over the active dispatch packet. The violation codes are about **declarations** — `missing_policy_boundary`, `missing_review_disposition`, `non_claims_not_declared`, `unsafe_class_weakened`, `severe_changed_test_risk`, `malformed_packet`. It confirmed the agent had filled in the paperwork correctly. It did not confirm that an independent reviewer ran against this commit, that tests were collected and passed on this head, or that acceptance examples were exercised. That is the gap the Method's gate fills.

What was right inside it, and is worth carrying (see the map in §4): Golden principles 5, 6 and 11 ("tests must not be weakened", "a green suite is proof, not a verdict", Honest Scales as "not accepted if proof became easier while the claim became stronger"); the four-way classification of a test change as stricter / equivalent / weaker / unclear; the claim-channel question ("what would make this claim false, and what evidence proves it"); the proof-label rule of one label per evidence axis, PROOF or NOT_COVERED, never blended; the pre-PR statuses ready / risky / blocked / not_proven; the Parapet-before-Power capability record (power granted, possible harm, parapets, forbidden actions, proof required) for elevated authority; the Product Risk Profile's four questions (high-risk claims, data boundaries, permission boundaries, external side effects); and the rule that important invariants become enforceable guards.

What the volume tells you: forty checks, eighteen skills and a 617-line trace schema are what happens when every good idea is given its own document and loaded into the agent's reading list. The ideas were sound. Their form was the cost.

## 2. APH Lite in numbers

Started 23 August as the reimplementation of "the surviving behaviours" of v0.5. Nine modules (models, paths, policy, evidence, git_state, contracts, mandate, anchored, cli, a Hermes adapter) and 34 test files, many of them the Q28–Q49 series. The v1 programme was authorised on 5 September under a 12,000-line ceiling; stage 1 was released; the plan's own full-programme forecast is above the ceiling.

What exists and works: a Change Contract drafted deterministically from an outcome sentence, a content digest, an append-only approval record, and a status model of unapproved / approved / stale / invalid. A path policy (ALLOW / REQUIRE_APPROVAL / BLOCK) that is not wired to any hook. An evidence appender with no caller. Read-only Git facts. Hermes tools.

What does not exist, by decision: hooks, a verifier, an owner report, a merge gate, baseline currency checks, uninstall. Its own `aph doctor` prints the NOT_COVERED list and the README says plainly that in this phase it is everything that matters.

Where the effort went: the README is dominated by descriptor-anchored opens, no-follow directory walks, symlink and hard-link refusal, TOCTOU windows, witnessed cleanup, PATH sanitisation and executable sealing, Git filter-driver and submodule refusals — all defending against a same-UID actor on the developer's own machine. The "Q39 accepted platform boundary" paragraph concedes that POSIX cannot close the creation-to-bind window and that active same-UID substitution is neither proved nor sandboxed. That is not a flaw in the engineering; it is the platform. The conclusion it points to is the one GPT reached from outside: a directory on the developer's own unrestricted filesystem is not an access-control boundary, however carefully it is opened.

APH Lite's lasting contribution is that it proved this, at some cost, so it does not need proving again.

## 3. The finding

Both repositories spent their budget where the return was lowest. v0.5 verified paperwork and loaded the agent with instructions. Lite hardened a boundary that cannot be held locally. Neither ever checked the thing an owner needs checked: that independent review and verification ran, on this exact commit, with results that passed.

Agentika Method relocates the boundary instead of hardening it. The gate lives in the Method repository, runs as a reusable GitHub workflow pinned by version, publishes a required check under GitHub's identity, and the product repository's branch protection requires that check. The candidate branch never has write access to the gate, so nothing that happens on a developer's machine can touch it. Contract approval becomes an owner action on GitHub (a PR review approval or an issue comment from the owner's authenticated account), which resolves the "not proof of owner identity" caveat that Lite had to repeat on every command.

This deletes an entire class of work: no descriptor anchoring, no snapshot cleanup semantics, no PATH sealing, no local trace store to protect. Local pre-commit hooks become optional fast feedback, never the boundary. The gate reads CI artefacts and GitHub facts from a clean checkout and nothing else.

## 4. Extraction map

Form is the point: every surviving item lands as one of **instruction** (a line in context), **fence** (configuration that is enforced), **receipt** (evidence captured outside the agent), or **doctrine** (an essay for humans, never loaded).

| Source | Item | Destination in Method | Form |
|---|---|---|---|
| v0.5 Golden principles 5, 6, 11 | Tests not weakened; green is proof not verdict; proof easier while claim stronger = reject | `install/AGENTS.md` (present); gate rule 3 | Instruction + fence |
| v0.5 working rules | Test change classified stricter / equivalent / weaker / unclear | `agents/reviewer.md` | Instruction |
| v0.5 claim-channel matrix | "What would make this claim false; what evidence proves it" | `agents/verifier.md` | Instruction |
| v0.5 proof-label taxonomy | One label per evidence axis; PROOF or NOT_COVERED; never blended | `templates/OWNER_REPORT.md` evidence-type column; observed / judged / not verified | Template + gate rule 5 |
| v0.5 pre-PR gate statuses | ready / risky / blocked / not_proven | Report status READY / BLOCKED / INCOMPLETE; "not proven" is INCOMPLETE, never READY | Template + gate |
| v0.5 capability-safety (Parapet) | Power granted / possible harm / parapets / forbidden / proof required | `templates/CHANGE.md`, High-risk block only | Template, on demand |
| v0.5 Product Risk Profile | High-risk claims, data boundaries, permission boundaries, external side effects | `install/PROJECT.md`, four lines | Instruction, once per product |
| v0.5 `ai-constraint-guards` | Important rules become enforceable checks | `PROJECT.md` Enforced-boundaries table (present) | Fence |
| v0.5 enforcement lesson | A green job conclusion is insufficient; read the step results | `gate/GATE_DESIGN.md` | Fence |
| v0.5 warn / fail / off | A mode switch with a logged rollback | Gate configuration | Fence |
| v0.5 TRACE_SCHEMA (617 lines) | JSONL event ontology | A ten-field receipt per stage | Receipt |
| v0.5 QUALITY_SCORING, CRAP ≤ 6.0 | Complexity thresholds as gates | `doctrine/` only; the reviewer asks the follow-up-change question | Retired as gate |
| v0.5 memorial-stone recall script | Recalled lessons with Unicode neutralisation | Regression tests; optional `LESSONS.md` ≤ 20 lines | Retired mechanism |
| v0.5 skill chain, 40 checks, exec-plans, workpads, dispatch packets, heartbeat WORKFLOW, mutation and semantic-stability schemas, SANDBOX_POLICY, THREAT_MODEL | The process layer | Stay frozen in v0.5; ideas summarised in `doctrine/` | Doctrine |
| Lite contracts | Draft → digest → approval; unapproved / approved / stale / invalid | Gate rule 1 (contract version matches); approval is a GitHub owner action | Fence |
| Lite path policy | ALLOW / REQUIRE_APPROVAL / BLOCK | Claude Code `permissions.allow` / `deny` in settings; protected paths in branch protection | Fence (config, not code) |
| Lite evidence appender | Bounded JSONL append | CI artefacts and receipts, outside the candidate's write authority | Receipt |
| Lite filesystem hardening | paths / anchored / snapshot / cleanup / PATH sealing | Removed by design; the reason is recorded in `doctrine/parapet-before-power.md` | — |
| Lite Hermes adapter | Read-only tools, CLI, skill | Later, via `gate/ROLE_BRIEFS.md`; Claude Code and Codex first | — |
| cleanclaudedev | Plugin shape; e2e preview workflow uploading screenshots and a Playwright report to the PR | Plugin manifest; the verifier's browser evidence path | Fence + receipt |

## 5. Ceilings

- Instruction layer in a product repo: `AGENTS.md` + `CLAUDE.md` + `PROJECT.md` under 150 lines combined, measured with `/context` (Claude Code's own guidance is under 200 per file). Today: 74 before `PROJECT.md` is filled; `PROJECT.md` is capped at 75.
- Each subagent prompt under 60 lines.
- Gate v0 (`CHG-000`, G1–G13) under about 1,500 lines including its tests. It reads CI artefacts and GitHub facts; it defends nothing locally.
- Skills at v1: zero.
- Ledger review at every milestone (`ledger/COMPONENTS.md`).

For contrast: Lite's stage 1 alone was authorised at a 12,000-line ceiling, for a layer whose own doctor reports that nothing that matters is covered.

## 6. What stays where

- v0.5 stays frozen. It is the reference and the doctrine's source.
- Lite stays as is. Its contract model is reused conceptually; its hardening is not ported. If Hermes support is wanted later, the adapter pattern is the part to look at.
- Agentika Method is the successor line. It contains the three instruction files, two subagents, two commands, two templates, the gate, the ledger and the doctrine — and nothing that has not earned a place under the ledger's rules.
