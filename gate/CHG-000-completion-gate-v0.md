# Change contract — Completion gate v0 (minimum trusted runner)

Contract ID: CHG-000 · Version: 1 · Status: Draft — awaiting owner approval
Source plan: `host/RUNNER_SPEC.md` (this pack), sections "Gate policy" and "Acceptance tests for the runner itself"

<!-- This is the first real job for the loop: build the thing that makes the loop enforceable, using the
loop. The runner spec's own acceptance tests are the acceptance examples. Adjust the target repository
and the G-examples, then approve with a recorded action. -->

## 1. What we are delivering
- User: the owner (Tim) and the orchestrating agent.
- Problem: the delivery loop is instructed and reported but not enforced. "Reviewed and verified" is currently an agent's claim.
- Observable outcome: for any pull request in [target repository], a required CI check named `delivery-gate` passes only when the required stage evidence exists, belongs to the PR's head commit and the approved contract version, and passed. Otherwise it fails with a plain-English reason in the check summary.

## 2. What counts as success — acceptance examples
| ID | Situation | Agreed result |
|---|---|---|
| G1 | PR with contract reference, review receipt, verification receipt and passing tests, all for the head commit | `delivery-gate` passes; summary lists each requirement as satisfied |
| G2 | Review receipt missing | Fails: "independent review not recorded for <commit>" |
| G3 | Test job ran but collected zero tests | Fails: "no tests collected" |
| G4 | A mandatory acceptance test (ID from the contract) was skipped | Fails, naming the skipped ID |
| G5 | Lint or build failed | Fails |
| G6 | Receipts refer to an earlier commit than the PR head | Fails: "evidence stale" |
| G7 | Contract version in the receipts differs from the approved version the PR references | Fails: "contract mismatch" |
| G8 | Review receipt contains an unresolved finding marked Blocker | Fails, naming the finding |
| G9 | The gate workflow file or its configuration was modified in the PR | Fails until separately approved by the owner (label or review approval) |
| G10 | A required stage reports "provider unavailable" | Fails; absence is never converted into a pass |
| G11 | Repair: a new commit with fresh receipts after a G2–G8 failure | Passes on the new commit only; the old commit's status is unchanged |
| G12 | An approved baseline exception exists for a known pre-existing failure | Passes, with the exception visibly recorded in the summary |
| G13 | Verification receipt marks a required example NOT VERIFIED | Fails, naming the example |

## 3. What must remain true
- The implementing agent's credentials cannot edit the gate workflow, the receipt store or branch protection. Enforce with repository permissions and protected paths, not instructions.
- A receipt records: commit, contract version, stage, model and session identity as reported at the invocation boundary, command, exit status, test counts, timestamp.
- Observed / judged / not verified stay explicit in receipts and in the summary.
- No provider tokens or publishing credentials are exposed to candidate-code execution.
- Branch protection requires `delivery-gate` from the expected source, and a skipped or neutral status does not satisfy it.

## 4. Out of scope
- Cryptographic attestations · a task database · an event ontology · a Grok adapter · dashboards · replacing existing CI jobs.

## 5. Evidence required
- A test suite for the gate that exercises G1–G13 with fixture receipts, run in CI.
- One demonstration PR in the target repository showing G1 and G2 live, with links.
- A screenshot or settings export showing the branch protection rule and required-check source.

## 6. Authority granted
- Free choice of implementation. GitHub Actions plus a small script is the expected shape; anything simpler that meets G1–G13 is acceptable.
- Separate approval before: changing branch protection on `main`; adding any secret to the repository; granting any bot or app write access.

## 7. Delivery profile
- Risk: High (this is control infrastructure).
- Stages: implement → freeze → independent review → verification (G1–G13 executed, not read) → adversarial review focused on bypass paths → repair (2 cycles) → owner acceptance.
- Providers: Claude orchestrator · Codex implementer · fresh Claude reviewer · fresh Claude verifier · Codex adversarial review.

## 8. Approval
- Not yet approved. Owner to adjust the G-examples and target repository, then approve with a recorded action.
