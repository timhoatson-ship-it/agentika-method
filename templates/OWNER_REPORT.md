# Delivery report — [change title]

**Status:** READY FOR OWNER ACCEPTANCE / BLOCKED / INCOMPLETE — **not deployed**
Contract: [CHG-### v1] · Candidate: [commit id] · Base: [branch @ commit] · Run: [run id or CI link]

<!-- Factual fields (status, results, identities, links, counts) come from the runner's receipts.
The orchestrator writes the explanations. Nothing in an explanation may soften a failed or
unverified result. If there is no trusted runner yet, say so under Limitations: the results are
then agent-reported, not runner-recorded. -->

## Delivered
[Two or three sentences in the owner's language: what a user can now do.]

## Acceptance results
| ID | Situation | Result | Category | Evidence type | Evidence |
|---|---|---|---|---|---|
| A1 | … | PASS / FAIL / NOT VERIFIED | Observed / Judged | test / browser / database / API / CI / runtime | [test name and run link / trace / screenshot / database check] |
| A2 | … | | | | |

Categories: **Observed** — a tool produced this result (a test run, a database value, a denied request). **Judged** — an agent's assessment. **Not verified** — the check could not run, the integration was mocked, or the environment was unavailable. These never blend into one green paragraph.

## Issues found during review or verification, and what happened
- [Finding → fixed in commit … → re-verified against the final candidate (A2 re-run: PASS)]
- [Finding rejected → reason and evidence → independent reassessment if material]

## Code-quality judgement (from the independent reviewer)
- Blockers: [none, or list]
- Concerns: [list with location]
- Where a realistic follow-up change would belong: [one line]

## Limitations and unknowns
- [Mocked integrations, untested environments, skipped optional checks and why, pre-existing failures under a baseline exception, budget exhausted, …]

## Try it
- Preview: [URL] · Sign in as: [synthetic test user] · Do: [the main journey in three steps]

## Traceability
- Approved contract: [link and version]
- Implementer: [model id, session id] · Reviewer: [model id, session id] · Verifier: [model id, session id]
- CI run: [link] · Tests: [collected / passed / failed / skipped] · Preview build: [id]
- Usage: [tokens or cost, if available] · Repair cycles used: [n of budget]

## Owner decisions
- [ ] Accept as delivered
- [ ] Accept with the limitations above noted
- [ ] Request changes: …
- [ ] Release authorised — a separate decision. For stateful changes, name the backup/restore or roll-forward plan: [plan]. A post-deployment smoke check of the deployed version is required.
