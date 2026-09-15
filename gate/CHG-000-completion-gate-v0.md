# Change contract — Completion gate v0 (minimum trusted runner) — MIRROR

> Mirror of the authoritative contract: issue #1 of timhoatson-ship-it/agentika-method.
> Approved v1 by @timhoatson-ship-it (comment 2026-09-08T10:54:04Z). Body last edited 2026-09-08T10:50:21Z.
> SHA-256 of the issue body as the gate computes it (CRLF→LF, trailing newlines stripped): 7f874fab50198d2eff49931f8c5ba50219ea7c5ae23d270c9650996b46354fe5
> If this file and the issue differ, the issue wins. Do not edit the issue body: that makes the contract stale.
> Superseded on the check name and permissions by CHG-001 (issue #4): the required check is the `delivery-gate / evaluate` job conclusion; no check run is published through the Checks API, and the `checks: write` permission listed in the body below is no longer requested.
> Superseded on checks-receipt provenance by CHG-001: the checks receipt is candidate-authored, not observed (see GATE_DESIGN.md).

---

# Change contract — Completion gate v0 (minimum trusted runner)

Contract ID: CHG-000 · Version: 1 · Status: Draft — awaiting owner approval
Source plan: `gate/RUNNER_SPEC.md`, sections "Gate policy" and "Acceptance tests for the runner itself"; design in `gate/GATE_DESIGN.md`

> **How to read this issue.** The text below is the seed contract (`gate/CHG-000-completion-gate-v0.md` at commit `9b8a19c`) with the orchestrator's proposed adjustments applied. Every adjustment is marked **⚑ ADJUSTED** inline and listed with its original wording under "Proposed adjustments" at the end. Approving with the comment `Approved v1` approves this issue body as written, adjustments included. To reject or change an adjustment, comment or edit before approving; that produces v2.
>
> Once approved, **this issue body is the authoritative copy** of CHG-000. The file in `gate/` becomes a mirror and is updated to match in stage 1.

## 1. What we are delivering
- User: the owner (Tim) and the orchestrating agent.
- Problem: the delivery loop is instructed and reported but not enforced. "Reviewed and verified" is currently an agent's claim.
- Observable outcome: for any pull request in **`timhoatson-ship-it/agentika-method`** (⚑ ADJUSTED A1: target repository named), a required CI check named `delivery-gate` passes only when the required stage evidence exists, belongs to the PR's head commit and the approved contract version, and passed. Otherwise it fails with a plain-English reason in the check summary.

## 2. What counts as success — acceptance examples
| ID | Situation | Agreed result |
|---|---|---|
| G1 | PR with contract reference, review receipt, verification receipt and passing tests, all for the head commit | `delivery-gate` passes; summary lists each requirement as satisfied |
| G2 | Review receipt missing | Fails: "independent review not recorded for <commit>" |
| G3 | Test job ran but collected zero tests | Fails: "no tests collected" |
| G4 | A mandatory acceptance test (ID from the contract) was skipped | Fails, naming the skipped ID |
| G5 | Lint failed, or the test job did not run to completion (⚑ ADJUSTED A5: "build" is n/a for this target) | Fails |
| G6 | Receipts refer to an earlier commit than the PR head | Fails: "evidence stale" |
| G7 | Contract version in the receipts differs from the approved version the PR references, or the contract digest in the receipts differs from the approved contract's digest (⚑ ADJUSTED A2) | Fails: "contract mismatch" |
| G8 | Review receipt contains an unresolved finding marked Blocker | Fails, naming the finding |
| G9 | The gate workflow file, the caller workflow, the gate configuration, or the instruction and subagent files (`AGENTS.md`, `CLAUDE.md`, `PROJECT.md`, `.claude/agents/**`) were modified in the PR (⚑ ADJUSTED A4, A10: paths named) | Fails until separately approved by the owner (label or review approval) |
| G10 | A required stage reports "provider unavailable" | Fails; absence is never converted into a pass |
| G11 | Repair: a new commit with fresh receipts after a G2–G8 failure | Passes on the new commit only; the old commit's status is unchanged |
| G12 | An approved baseline exception exists for a known pre-existing failure | Passes, with the exception visibly recorded in the summary |
| G13 | Verification receipt marks a required example NOT VERIFIED | Fails, naming the example |

### 2a. Mechanics that make G1, G7, G9 and G12 executable (⚑ ADJUSTED A2, A3, A4, A6 — all new)
- **Contract reference (G1, G7):** the PR body contains one line matching `Contract: CHG-<n> v<version> (#<issue>)`. The gate reads that issue.
- **Approval (G7):** an approved contract is an issue whose body header says `Version: <v>` and which carries a comment `Approved v<v>` from an account in the gate configuration's `owners` list (v0: `timhoatson-ship-it` only). The contract **digest** is the SHA-256 of the issue body. If the issue body was edited after the approval comment, the contract is `stale` and the gate fails with "contract mismatch (edited after approval)".
- **Receipt provenance in v0 (G1–G3, G6, G8, G10, G13):** the *checks* receipt (lint, tests collected / passed / failed / skipped, per-acceptance-ID results from the test report) is produced by the gate workflow itself, so it is **observed**. The *review*, *verify* and *adversarial* receipts are produced outside CI in v0, because those stages run as Claude Code subagents and Codex on the orchestrator's machine. They are submitted as **PR comments** containing a fenced ` ```receipt ` JSON block with the ten fields in `GATE_DESIGN.md`, posted by an account in the gate configuration's `receipt_submitters` list (v0: the owner account, which the orchestrator's `gh` session uses). The gate validates every field, that `commit` equals the PR head, that the contract id / version / digest match, and that results passed. It **cannot** independently attest that the named model produced the receipt; in v0 those three stages are therefore **agent-reported**, and the check summary says so. Why comments and not committed files: a committed receipt changes the head commit it describes, and a file in the candidate branch is inside the implementer's write authority; a comment is not. v1 moves these stages into CI.
- **G9 separate approval:** either the label `gate-change-approved` added by an owner account (the gate checks the timeline for who added it), or a PR review approval by an owner account on the head commit.
- **G12 baseline exception:** a PR comment by an owner account matching `Baseline exception: <check or test id> — <reason>`. The gate treats only the named id as excepted and prints the exception in the summary.
- **Clean-tree binding (⚑ ADJUSTED A11, new):** every receipt carries `tree` (the head commit's tree id) as well as `commit`, and `dirty: false`. The checks receipt is produced from CI's clean checkout of the head SHA. Review and verify receipts are produced only after the stage confirms `git rev-parse HEAD` equals the candidate **and** `git status --porcelain` is empty; the verifier runs from a fresh worktree of the candidate SHA, not the orchestrator's working copy. A receipt with `dirty: true` or a `tree` that does not match the head commit fails as "evidence stale".
- **Identity fields (⚑ ADJUSTED A12, new):** `model_id` and `session_id` are copied from the invocation boundary's own output, never from the model's text. For Codex stages the boundary is the plugin's job record (`threadId`, `turnId`); the Codex runtime does not expose the model id, so `model_id` is recorded as `unreported` with the requested model, if any. For Claude subagents the boundary is the Agent tool result (`agentId`) and the host's configured model. `unreported` is printed as such in the summary; it is never filled in from the model's own claim.

## 3. What must remain true
- The implementing agent's credentials cannot edit the gate workflow, the receipt store or branch protection. Enforce with repository permissions and protected paths, not instructions.
- ⚑ ADJUSTED A10 (new): the reviewer and verifier subagent definitions, `CLAUDE.md` (which imports `AGENTS.md`) and `PROJECT.md` live in the candidate branch and are loaded into every fresh subagent session. A candidate can therefore edit its own review or verification instructions. In v0 this is made visible, not prevented: any PR touching those paths fails G9 until an owner approves it, and the review and verify stages remain agent-reported. Prevention (role definitions loaded from the published plugin at a pinned version, and the stages run in CI) is v1.
- ⚑ ADJUSTED A4 (new): a check-based rule cannot detect a PR that replaces the caller workflow with a fake job also named `delivery-gate`, because the real gate never runs. That path is closed only by GitHub protection: a ruleset "Require workflows to pass before merging" pinned to `timhoatson-ship-it/agentika-method/.github/workflows/gate.yml`, or, if unavailable on this plan, required owner review plus CODEOWNERS on `.github/workflows/`. The gate's own G9 rule covers the visible-modification case; the owner's protection settings cover the substitution case. Both are stated in the report; neither is claimed as the other.
- A receipt records: commit, contract version and digest, stage, model and session identity as reported at the invocation boundary, command, exit status, test counts, timestamps.
- Observed / judged / not verified stay explicit in receipts and in the summary.
- No provider tokens or publishing credentials are exposed to candidate-code execution. The gate workflow needs only the default `GITHUB_TOKEN` with `contents: read`, `pull-requests: read`, `issues: read`, `checks: write`.
- Branch protection requires `delivery-gate` from the expected source, and a skipped or neutral status does not satisfy it.

## 4. Out of scope
- Cryptographic attestations · a task database · an event ontology · a Grok adapter · dashboards · replacing existing CI jobs · running the review and verification stages inside CI (v1).

## 5. Evidence required
- A test suite for the gate that exercises G1–G13 with fixture receipts and a stubbed GitHub API, run in CI on this repository.
- Demonstration PRs in this repository showing G1 and G2 live, with links. (⚑ ADJUSTED A7: "PRs", because G1 and G2 need different states of the same head; the owner opens the demonstration PRs.)
- A screenshot or settings export showing the branch protection rule and required-check source — supplied by the owner, because branch protection is the owner's action.

## 6. Authority granted
- Free choice of implementation. GitHub Actions plus a small script is the expected shape; anything simpler that meets G1–G13 is acceptable. Language: implementer's choice; Python 3 with pytest is acceptable.
- Size target: under about 1,500 lines including tests. Orchestrator's forecast at drafting time: roughly 1,250 (workflow ~120, evaluator ~450, config and schema ~60, tests and fixtures ~620). If the forecast is exceeded during stage 1, stop and report what is being defended that should be delegated to GitHub.
- Separate approval before: changing branch protection on `main`; adding any secret to the repository; granting any bot or app write access.

## 6a. Parapet (High-risk profile)
- Power granted: the implementer may create `.github/workflows/gate.yml`, the caller workflow, `gate/` code and tests, and the receipt schema.
- Possible harm: a gate that passes when it should fail; a gate that can be bypassed from the candidate branch.
- Parapets: the gate runs with read-only repository permissions; no secrets; branch protection is the owner's action; nothing merges to `main` until the owner has read the report.
- Forbidden: enabling the Codex plugin's stop-review gate; changing branch protection; adding secrets; porting code from APH v0.5 or APH Lite.
- Proof required before acceptance: G1–G13 executed with observed results; G1 and G2 on live PRs; adversarial review findings on bypass paths resolved or explicitly risk-accepted.

## 7. Delivery profile
- Risk: High (this is control infrastructure).
- Stages: implement → freeze → independent review and verification in parallel (G1–G13 executed, not read) → adversarial review focused on bypass paths → repair (2 cycles maximum) → owner report.
- Providers: Claude orchestrator · Codex implementer via `/codex:rescue` (the `codex:codex-rescue` subagent) · fresh Claude `reviewer` subagent · fresh Claude `verifier` subagent · Codex adversarial review via `/codex:adversarial-review`. The Codex plugin for Claude Code 1.0.6 is installed and smoke-tested on both paths (⚑ ADJUSTED A8, revised: the earlier CLI fallback wording is withdrawn). The stop-time review gate is disabled and stays disabled.

## 8. Approval
- Not yet approved. Owner approves by commenting `Approved v1` on this issue.
- Assumptions, both resolved before approval:
  1. **GitHub plan: resolved.** Owner confirms GitHub Pro. Independently consistent with the API: reading branch protection on this private repository returns 404 "Branch not protected" (a Free account gets 403 "upgrade"), and the rulesets endpoint returns an empty list rather than 403. Branch protection and rulesets are therefore available here while the repository stays private.
  2. **Codex delegation path: resolved.** Plugin installed; see §7.

---

## Proposed adjustments (⚑) — original wording and reason

| # | Where | Original | Proposed | Reason |
|---|---|---|---|---|
| A1 | §1, header | `[target repository]`; `host/RUNNER_SPEC.md` | `timhoatson-ship-it/agentika-method`; `gate/RUNNER_SPEC.md` | Placeholder and stale path in the seed. |
| A2 | G7, §2a | "approved version the PR references" — no definition of reference, approval or digest | PR body line `Contract: CHG-<n> v<v> (#<issue>)`; approval = owner comment `Approved v<v>`; digest = SHA-256 of issue body; edited-after-approval = stale | G1 and G7 are not executable without these; matches `GATE_DESIGN.md` Decision 2 and your instruction that the comment, not a file, is the approval. |
| A3 | §2a | Receipts "written by the workflow step that ran the stage" (`GATE_DESIGN.md`) | Checks receipt produced by the gate workflow (observed); review / verify / adversarial receipts submitted as PR comments by a listed account, validated but agent-reported in v0 | Those stages do not run in CI in v0. Committing receipts would change the head commit and sit inside the implementer's write authority. This states the v0 limit rather than hiding it. |
| A4 | G9, §3 | "The gate workflow file or its configuration was modified" | Paths named (gate workflow, caller workflow, gate config); approval = owner label or owner review on head; the fake-caller substitution path is named as closable only by GitHub protection | The substitution bypass is real and no check can see it. Saying so keeps the report honest and tells the owner exactly which setting closes it. |
| A5 | G5 | "Lint or build failed" | "Lint failed, or the test job did not run to completion" | Python target has no build step; "did not run to completion" covers cancelled jobs, which `RUNNER_SPEC.md` requires. |
| A6 | G12, §2a | "An approved baseline exception exists" — mechanism undefined | Owner PR comment `Baseline exception: <id> — <reason>` | Makes G12 executable. |
| A7 | §5 | "One demonstration PR ... showing G1 and G2 live" | "Demonstration PRs", opened by the owner | G1 (pass) and G2 (missing review) are different evidence states; you said you open the demonstration PRs yourself. |
| A8 | §7 | "Codex implementer · Codex adversarial review" via the plugin | Same, now confirmed: plugin 1.0.6 installed, both paths smoke-tested, review gate disabled | Originally proposed a CLI fallback because the plugin was absent; withdrawn once the plugin was installed. Kept in the table so the change history is visible. |
| A9 | §4, §6 | — | Added: running review / verify stages in CI is out of scope (v1); size forecast recorded; permissions the gate needs listed | Fixes the v0 boundary and makes the size target checkable. |
| A10 | G9, §3 | Protected paths: gate workflow and configuration only | Also `AGENTS.md`, `CLAUDE.md`, `PROJECT.md`, `.claude/agents/**`; stated that candidate-editable instructions are a v0 limit | Codex adversarial review of the Stage 0 diff (issue comment below): candidate-editable subagent definitions and project instructions can alter the review's own policy. Visible and owner-approved in v0; prevented in v1. |
| A11 | §2a, receipts | Receipt binds to `commit` only; verifier checks `git rev-parse HEAD` | Add `tree` and `dirty: false`; verifier confirms a clean tree and runs from a fresh worktree of the candidate SHA | Same review: HEAD is unchanged by uncommitted edits, so a HEAD check alone does not bind the verified code to the candidate. The `verifier.md` brief gains one line in stage 1. |
| A12 | §3, receipts | "model and session identity as reported at the invocation boundary" | Field sources named per provider; `unreported` allowed and printed, never inferred | Smoke test showed the Codex runtime does not expose the model id, while the plugin job record exposes `threadId` and `turnId`. Honest receipts need a defined value for that case. |

