# Gate design — where the boundary lives and what a receipt is

Companion to `RUNNER_SPEC.md` (what the gate must do) and `CHG-000-completion-gate-v0.md` (the contract for building it). This note fixes the three decisions that make the gate small.

## Decision 1 — the boundary is remote, not local

The gate is a reusable GitHub Actions workflow in the `agentika-method` repository, called from each product repository as `uses: <owner>/agentika-method/.github/workflows/gate.yml@v1` and pinned by tag or commit. The required check is the `evaluate` job's own conclusion — `delivery-gate / evaluate` when the caller's job is named `delivery-gate` — not a check run published through the Checks API. Each product repository's branch protection requires that check, from that source, on `main`.

Consequences:

- With the caller's version pin unchanged, the candidate branch cannot change the gate's logic: the evaluator uses the pinned trusted checkout. A candidate can replace the caller or its pin, so this boundary depends on repository protection and separate owner approval for caller changes ([CHG-000 A4](CHG-000-completion-gate-v0.md)).
- Nothing on a developer's machine is trusted or defended. Local pre-commit hooks may exist for speed; they are never the boundary. The entire filesystem-hardening problem APH Lite worked on does not arise, because the gate never reads the developer's filesystem.
- The gate's own tests (G1–G13) run in the Method repository. Product repositories inherit a tested gate by version bump.
- Rollback is a version pin change only, logged as such. The evaluator also accepts `--mode warn` for a maintainer's local diagnostic run; the published workflow always runs `--mode fail` and never selects `warn`.

## Decision 2 — approval is an owner action on GitHub

An approved contract is: a contract file (or issue) at a specific version, referenced by the PR, with an approval recorded as an action by the owner's authenticated GitHub account — a PR review approval on the contract commit, or an issue comment containing the contract digest, from an account listed as owner in the gate configuration.

Consequences:

- "An agent-authored approval file is not owner identity" (Lite's recurring caveat) is resolved by not using files as approval.
- The gate checks: contract reference present; approval by an owner account; approval digest equals the contract content digest at the head commit; contract not edited after approval (else `stale`).
- The APH Lite state model survives unchanged: unapproved / approved / stale / invalid.

## Decision 3 — a receipt is ten fields, produced by the stage runner, not the agent

Each required stage (checks, review, verification, and adversarial review when the profile requires it) writes one receipt as a CI artefact:

```
stage:            checks | review | verify | adversarial
commit:           <sha the stage ran against>
contract:         <id>@<version>, <digest>
model_id:         <as reported by the invocation boundary, not by the model>
session_id:       <as reported by the host>
command:          <exact command line>
exit_status:      <integer>
tests:            collected / passed / failed / skipped   (checks and verify)
findings:         [{severity, id, resolved: true|false}]  (review and adversarial)
results:          [{acceptance_id, result: PASS|FAIL|NOT_VERIFIED, category: observed|judged}]  (verify)
started / ended:  <timestamps>
```

Receipts are written by the workflow step that ran the stage, from the tool's own output. The agent's narrative is not an input. Receipts are uploaded as artefacts named by commit, so an old receipt cannot be presented for a new head.

## What the gate evaluates (from `RUNNER_SPEC.md`, in gate terms)

1. Contract: referenced, approved by an owner account, digest matches, not stale.
2. Stages: every stage the contract's profile requires has a receipt for the head commit.
3. Checks: build, lint and tests ran; tests collected > 0; no mandatory acceptance ID skipped.
4. Review: no finding with severity Blocker and `resolved: false`.
5. Verify: every required acceptance ID has result PASS with category observed; any NOT_VERIFIED on a required ID blocks.
6. Protection: no change to the gate call, its inputs, or branch-protection-relevant files in the PR without a separate owner approval (label or review).
7. Fallbacks: a stage receipt reporting provider unavailable is a failure, never a pass.
8. Baseline exceptions: a pre-existing failure passes only if an owner-approved exception naming it exists, and the exception is printed in the check summary.

The check summary lists each rule as satisfied or failed with a plain-English reason. A green job conclusion is never read as a pass; the gate reads its own rule results. This is the v0.5 lesson, kept.

**Checks are candidate-authored, not independently observed.** The checks stage confirms that `setup_command`, `lint_command` and `test_command` ran inside the isolated container and records their exit statuses and the JUnit report those commands produced — but that report is written by a process running the candidate's own code, so a rewritten `reports/junit.xml`, an `os._exit(0)` before capture, or a `.pytest.ini` plus a root module that intercepts execution is not detected here. Path protection cannot close this class on its own: protecting `tests/**` itself would require owner approval on every ordinary product PR. The controls are the other two independent stages instead — the reviewer classifies test and configuration changes and would flag a rewritten assertion or a silenced lint target, and the verifier derives its own acceptance checks from the contract and exercises the candidate with its own harness, never the candidate's report. Accepted as unprotected by design: any file pytest collects or ruff reads, `.gitignore`, and any root-level module shadowing `ruff`/`pytest` for `python -m`. Nested Ruff/pytest/tox/setup/pyproject configuration and `.ignore` are cheap to protect and are now in `protected_paths` and `CODEOWNERS`. This supersedes CHG-000 §2a/A3, which called the checks receipt observed.

## What the gate does not do

- It does not decide architecture, run the agents, or choose providers. The orchestrator does that; the gate only confirms it happened.
- It does not prove the specification was complete, or that a reviewer's judgement was correct.
- It does not defend against the repository administrator. Repository permissions and GitHub's identity are the trust root.

## Size

G1–G13 as tests, one workflow file, one small script to evaluate rules against receipts and the GitHub API. Under about 1,500 lines including tests is the target; if it grows past that, something is being defended that should be delegated to GitHub.

## Calling the gate

```yaml
jobs:
  gate:
    permissions: {contents: read, pull-requests: read, issues: read}
    uses: timhoatson-ship-it/agentika-method/.github/workflows/gate.yml@PIN_ME
    with:
      lint_command: python -m ruff check .
      test_command: python -m pytest -q --junitxml=reports/junit.xml
```
Replace `PIN_ME` with the frozen workflow SHA. Inputs: the two commands above and `setup_command` (default `pip install -r requirements-dev.txt`). The workflow always publishes with `python -I gate/evaluate.py --mode fail`; a repository variable would be writable by any collaborator on a personal-account repository, so mode is not configurable there. `--mode warn` remains available for a maintainer's local diagnostic run of the evaluator only.
Trusted checkouts use `job.workflow_sha`, GitHub's workflow-context equivalent of the OIDC `job_workflow_sha` claim; `github.job_workflow_sha` is not a documented context property.
Checks needs PR/issue read permissions to capture the current head and issue digest before execution. Candidate commands run in Python 3.12 Docker, with read-only source and writable `/tmp` and a fresh host-owned reports directory outside the checkout mounted at `/work/reports`; any candidate `reports` path is rejected. No host token or trusted checkout enters the container.
The PR must have one `Contract: CHG-000 v1 (#1)` line. The issue's header declares its ID/version, §2 lists mandatory IDs, and §7 declares Low/Medium/High risk. Owner comment `Approved v1` approves that issue body; edits after approval fail. SHA-256 normalises CRLF to LF and removes trailing newlines.
Submit review/verify/adversarial receipts as owner PR comments (replace placeholder SHAs/digest/session with actual invocation evidence):
````text
```receipt
{"stage":"review","commit":"<40-hex head>","tree":"<40-hex tree>","dirty":false,"contract":{"id":"CHG-000","version":"1","digest":"<64-hex digest>"},"model_id":"unreported","session_id":"<boundary session>","command":"<actual invocation>","exit_status":0,"started":"2026-09-08T12:00:00Z","ended":"2026-09-08T12:01:00Z","findings":[]}
```
````
Verify replaces `findings` with `results: [{"acceptance_id":"G1","result":"PASS","category":"observed"}]` for every mandatory ID; adversarial uses findings. An unavailable provider adds `status: unavailable`; absence never passes. These stages remain agent-reported in v0.
Checks receipts include `setup_exit_status`, `lint_exit_status`, and `tests` counts plus `cases: [{"name":"test_g1_example","outcome":"passed"}]`; `exit_status` is the test exit code. Owner `Baseline exception: G4 — reason` excuses only G4 in checks/verify; `lint` excuses lint. Test exit 1 is excused only with reported failures all covered by exceptions; other nonzero exits still block. Conflicting current receipts block; old-head receipts cannot replace current evidence.
Each mandatory ID also needs at least one non-skipped, passed test case whose name matches that ID and no other mandatory ID; a case matching several IDs is evidence for none of them, and an ID without such a dedicated case fails "mandatory acceptance ID <ID> has no dedicated test" unless a baseline exception names it.
The summary lists the test names matching each mandatory ID for reviewer visibility; candidate-controlled tests and JUnit output do not prove test honesty in v0.
For this personal-account repository, require a pull request with owner review before merging, require `delivery-gate / evaluate` from the expected source, and require code-owner review for `.github/workflows/` and `gate/` via CODEOWNERS (A4). Ruleset required workflows are an organisation feature; this gate is `workflow_call`-only.
The shipped `.github/CODEOWNERS` covers these and the instruction paths; enabling the repository protection that uses it is the owner's action. GitHub accepts neutral/skipped required checks, so enforcement requires the published workflow to always run `--mode fail`, which it does unconditionally; `--mode warn` is a local evaluator diagnostic only and is never published as the required check.
G9 interprets contract §2a more strictly: the latest owner label application must follow the latest timeline `committed` or `head_ref_force_pushed` event; without such an event, the existing owner-label rule applies. An owner review on the current head also approves. Timeline `committed` events use the commit's committer date, not push time, so backdated commits can sort before a label; for protected-path PRs, prefer owner review approval on the head SHA, which GitHub binds to `commit_id`.
Receipt, approval and baseline-exception comments must have equal creation/update timestamps. An edited or undated approval or baseline-exception comment is ignored and reported. An edited or undated receipt comment is never trusted for any purpose, including its own `commit` field: its declared stage (if the JSON parses and names one) fails closed, otherwise every receipt-bearing stage fails closed, rather than the comment being silently dropped. Approvals use creation time.
The caller triggers on `pull_request` (opened, synchronize, reopened, labeled, unlabeled, edited) and `pull_request_review` (submitted, edited, dismissed) only; there is no `issue_comment` trigger, because such a run is associated with the default branch tip rather than the PR head, so its check would never appear on the PR. After posting a receipt, approval or baseline-exception comment, refresh the check with a PR edit (e.g. changing the description text — GitHub emits `edited` only on a real change), the `gate-change-approved` label, a pull request review event, or "Re-run all jobs"; posting or editing a PR comment does not trigger a new run.
If only the failed `evaluate` job is re-run, the run attempt increments while the checks artifact still belongs to the earlier attempt, so the session check fails closed; recover with "Re-run all jobs", not a re-run of the failed job alone.
The caller job's `concurrency` group is kept so runs on the same PR queue and finish in order, but `cancel-in-progress` is `false`: cancelling a superseded run served no purpose and instead raced the checks job's "Set up job" step, producing a false "checks not recorded" failure on every fresh `pull_request: opened` event. Safety against a stale verdict comes from the evaluator's publish-time re-read — `publish()` refetches the PR, its comments and reviews just before writing the summary and fails closed with "PR changed during evaluation; rerun" if anything material changed since evaluation began — not from an assumption about check-suite display; that GitHub judges the newest check suite regardless of a superseded run's own conclusion is unverified here.
A cancelled run's `evaluate` job never reaches its normal exit: GitHub records the job conclusion as `cancelled`, which branch protection does not accept as a passing required check, so a cancellation is fail-closed without any extra handling in the evaluator.
The contract-line parser checks `<details>`, `<script>` and `<style>` at line granularity, including openers split across lines and unterminated openers. It replaces HTML comments with a space (preventing tag-fragment reassembly), hides unclosed comments to the end, tracks nested tags, ignores details events inside open script/style regions, and strips fences matching its regex before scanning elements. It does not render Markdown. Known fail-open residuals include a backtick fence whose info string contains a backtick; an indented fence inside a list item; a literal closing tag that GitHub renders as text because a blank line has ended the HTML block — inside a code span, an attribute value or an indented code line — still counts as a closer; and a `</details>` inside a GFM table cell. Fence forms outside the regex (unclosed fences, longer closing runs, closing lines with trailing text, or indentation beyond its limit) can also leave a hidden candidate readable. Known fail-closed over-rejections include an opener mentioned in a code span anywhere before the contract line (this also makes the checks job's `--prepare` step fail, so PR authors must not write the literal tag text in the description), an opener inside a GFM table cell, a decoy line padded with zero-width characters, visible contract text in `<summary>`, a code span containing `<!--`, and a fence line inside an HTML comment block. Any hiding shape outside this model requires a trusted PR author. The durable fix is to render the body through GitHub's Markdown API and inspect the result with an HTML parser, proposed as a follow-up change separate from CHG-002's identity work, with the adversarial hiding corpora from CHG-001's review record committed as its test oracle.
The `gate-change-approved` label cannot be bound to a commit; it is accepted in v0 only because the owner is this personal-account repository's sole collaborator. Once the agent runs under its own GitHub identity, owner review approval on the head (already accepted by the gate) becomes the route, and the label path can be removed.
