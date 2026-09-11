# Change contract — CHG-001 — MIRROR

> Mirror of the authoritative contract: issue #4 of timhoatson-ship-it/agentika-method.
> Approved v1 by @timhoatson-ship-it (comment 2026-09-11T05:59:37Z). Body never edited.
> SHA-256 of the issue body as the gate computes it: 7924b20e38fba63ed8fa3625bbf5f91c5eb2e4945c4326b6a390355febdffc0b
> If this file and the issue differ, the issue wins.

---

# Change contract — Gate follow-ups: job check as the required check, protected-path completeness, contract-line hardening

Contract ID: CHG-001 · Version: 1 · Status: Draft — awaiting owner approval
Source plan: PR #2 report, "Limitations and unknowns"; adversarial passes on 1cc37f7 and 6a372c6; live findings on PR #2.

> Approve by commenting `Approved v1` on this issue. Do not edit the body after approving; a body edit makes the contract stale. This issue body is the authoritative copy; the file in `gate/` will be a mirror.

## 1. What we are delivering
- User: the owner and the orchestrating agent, and every product repository that will call the gate.
- Problem: three things learned live or adversarially after CHG-000. (a) The evaluator publishes a `delivery-gate` check run through the Checks API, which GitHub files under an older check suite, so branch protection had to be pointed at the evaluate job's own check instead; the API run, its `checks: write` permission and the documentation that names `delivery-gate` are now misleading. (b) Several candidate-editable instruction and configuration surfaces are not protected paths, and path matching has Unicode and trailing-character edge cases. (c) The contract-line parser rejects harmless bodies (a format example in a code fence) and accepts lines hidden inside `<details>`, `<script>` or `<style>`.
- Observable outcome: the required check is `delivery-gate / evaluate`, produced by the gate's own job with no Checks API call and no write permission; the rule table is readable in the job summary; the protected-path list covers every instruction and check-configuration surface in the repository; a contract line counts only when it is visible in the rendered PR body, and ordinary documentation of the format no longer blocks a PR.

## 2. What counts as success — acceptance examples
| ID | Situation | Agreed result |
|---|---|---|
| H1 | PR with contract reference, all current receipts and passing checks | Job `delivery-gate / evaluate` concludes success; no check run named `delivery-gate` is created by the gate; the rule table appears in the job summary with each rule satisfied |
| H2 | Any failed rule (for example the review receipt missing) | Job `delivery-gate / evaluate` concludes failure; the job summary names the failed rule with the same reason strings as CHG-000 (G2–G13 unchanged) |
| H3 | The reusable workflow's permissions | Neither job requests `checks: write`; the evaluate job requests only `contents: read`, `pull-requests: read`, `issues: read` |
| H4 | PR touching any of `doctrine/CLAUDE.md`, `tests/CLAUDE.md`, `.mcp.json`, `pyproject.toml`, `requirements-dev.txt`, `AGENTS.md ` (trailing space), `AGENTS.md.`, `İnstall/AGENTS.md` (U+0130) | Fails: "protected path changed without owner approval: <path>" |
| H5 | PR body with the genuine `Contract: CHG-001 v1 (#N)` line plus, inside a code fence, the format example `Contract: CHG-<n> v<version> (#<issue>)` | Parses to the genuine line and the PR is evaluated normally |
| H6 | PR body whose only contract line is inside `<details>`, `<script>` or `<style>` | Fails: "contract reference missing or malformed" |
| H7 | PR body with a visible contract line and a second well-formed contract line inside a fence or HTML comment | Fails closed: "contract reference ambiguous: 2 candidate lines" |
| H8 | An edited receipt comment (updated_at ≠ created_at) declaring `stage: checks` | Fails the stage set closed with a stated reason, not dropped silently |
| H9 | Mandatory ID with a skipped dedicated test and an owner `Baseline exception` for that ID | Passes; summary shows the exception and the `(skipped)` outcome (test added for the branch executed but untested in CHG-000) |
| H10 | G1–G13 from CHG-000 re-executed against this candidate | All PASS, observed, unchanged reason strings |
| H11 | Documentation: `gate/GATE_DESIGN.md`, `PROJECT.md`, `README.md`, the CHG-000 mirror's note | Name the required check as `delivery-gate / evaluate`, state the re-run-one-at-a-time rule and the cancelled-run behaviour, and no longer describe an API-published check run |
| H12 | Live: this change's own PR in this repository | After receipts and the owner's label, `delivery-gate / evaluate` is green and the merge box is clean with no other gate-related check required |

## 3. What must remain true
- Rules 1–8 of `gate/GATE_DESIGN.md` and their reason strings are unchanged; only the publication mechanism changes.
- The evaluate job never checks out candidate code; candidate commands still run only in the checks job's read-only container with no token.
- Path matching folds only the path side; patterns stay lower-case by convention (documented in `gate-config.json`'s test).
- Standard library only; no new dependencies.
- Size: net change at most +80 lines against `main` at `v1`; the removal of the Checks API path is expected to make it negative. If the forecast exceeds +80, stop and report.
- Receipts stay agent-reported PR comments (A3 of CHG-000). No change to receipt schema.

## 4. Out of scope
- A separate GitHub identity for the agent (bot account or fine-grained token) and the switch to 1-approval Code Owners review: owner infrastructure, proposed as CHG-002.
- Running review, verify and adversarial stages inside CI (v1 of the receipts model).
- Any change to the contract-approval mechanism or to `gate-config.json`'s `owners` / `receipt_submitters`.
- Rendering the PR body through GitHub's Markdown API (the complete fix for hidden contract lines); H6 covers the three element shapes found, and the residual is recorded.

## 5. Evidence required
- Tests for H1–H9 in `tests/test_gate.py`, each failing before its fix; G1–G13 tests untouched or stricter.
- Verifier executes H1–H10 against the real evaluator CLI with the HTTPS adapter faked, plus one real-container run of the checks stage.
- H12 observed on this change's own PR, with the run link in the report.
- Reviewer confirms `git diff --stat main...<candidate>` and the +80 ceiling.

## 6. Authority granted
- Implementation freedom within §3. Rename the evaluate job if a clearer check name results, provided the required-check name in the documentation and in the owner's settings instruction change together and H12 shows it live.
- Separate approval before: any change to `.github/workflows/delivery-gate.yml` beyond permissions, to receipt schema, or to branch protection.

## 6a. Parapet (High-risk profile)
- Power granted: edit `gate/**`, `.github/workflows/gate.yml`, `.github/workflows/delivery-gate.yml` (permissions block only), `.github/CODEOWNERS`, `gate/gate-config.json`, `tests/**`, documentation.
- Possible harm: a gate that passes when it should fail; a required check that stops being produced.
- Parapets: the gate evaluates this PR; the owner's label is required because protected paths change; the reviewer, verifier and adversarial stages run fresh on the frozen candidate; nothing merges until the owner reads the report.
- Forbidden: enabling any Codex review gate; changing branch protection; adding secrets; porting APH code.
- Proof required before acceptance: H1–H12 executed; adversarial pass on the final candidate with no Blocker for a sole-collaborator repository.

## 7. Delivery profile
- Risk: High (control infrastructure).
- Stages: implement → freeze → independent review and verification in parallel → adversarial review focused on the changed surfaces → repair (2 cycles) → owner report.
- Providers: Claude orchestrator (Fable 5.1) · Sonnet 5 implementer · Opus 5 reviewer · Opus 5 verifier · adversarial review by Opus 5, or Codex `/codex:adversarial-review` if credits are available at the time. Substitutions are recorded in the report, not approved by comment.

## 8. Approval
- Not yet approved. Owner approves by commenting `Approved v1` on this issue.
- Assumptions: none open. The owner's GitHub actions for this change are exactly two: this approval and the `gate-change-approved` label on the PR.

