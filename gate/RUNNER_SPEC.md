# Minimal trusted runner and completion gate — implementation specification

STATUS: NOT IMPLEMENTED IN THIS PACK.

## Purpose and limits

Provide stage execution, evidence capture and a truthful readiness result without
replacing native coding-agent runtimes or dictating implementation details. This
is a proposal to reduce accidental omission, stale evidence and self-certification.
It is not a formal verification system, a defence against an administrator who
controls the host, or a guarantee of product security or commercial suitability.

Prefer existing CI and runtime facilities. Reuse approved APH components only
where they demonstrably provide a necessary capability with little overhead.
Do not import the full APH policy stack merely to reuse a document format.

## Native execution

Use supported, unmodified Claude Code/Codex installations and their documented
interfaces. OpenAI currently provides a Codex plugin for Claude Code through the
Codex app server; the older `codex mcp-server` integration is deprecated. A native
plugin is a delegation convenience, not a substitute for candidate isolation,
protected CI or complete acceptance coverage. Grok Build supports headless runs;
qualify its adapter before trusting it as a required reviewer.

Use personal subscription authentication only in the provider's supported usage
context. Do not extract, proxy or share subscription credentials. Use appropriate
API or service authentication when building a hosted product/service. Confirm
applicable terms and installed versions at implementation time.

## Minimal state

Approved -> Implementing -> Candidate -> Reviewing/Verifying ->
Ready for owner acceptance OR Repairing OR Blocked/Incomplete.

Track one run ID, approved contract reference, candidate identity, stage receipts,
findings and repair count. Store execution outputs once and reference them.
Do not invent a second task database or an elaborate event ontology.

## Trust boundary

The implementer may edit the authorised product branch but cannot alter the
trusted runner, its credentials, accepted contract version, required-stage policy,
evidence store, readiness publisher or repository protection settings.

Enforce this using actual runtime/account permissions and protected configuration,
not only Markdown. A directory elsewhere on the same unrestricted filesystem is
not by itself an access-control boundary. Separate credentials and execution
contexts where needed. Keep production secrets out of candidate-code execution.

The authoritative contract is an exact approved version bound to an authenticated
owner action. An agent-authored approval file or digest is not owner identity.
Approved acceptance examples are visible to the implementer; hiding them is not
a requirement. Supplemental verifier tests may be independently generated.

Tests may legitimately evolve. Ordinary test improvements do not need an approval
ceremony; changes to acceptance meaning, required checks or control configuration
must receive separate review/approval. Protected workflow definitions must not be
silently replaced by versions from the candidate branch.

## Candidate integrity

Freeze a clean candidate commit/tree after initial implementation checks. Run
review and verification against that identity; log the tested base/merge context,
dependency lock state, build/deployment ID and relevant test environment.

Use a clean CI checkout or separate disposable workspace. A worktree assists
organisation but is not itself a security boundary. Candidate application sources
stay unchanged during verification. Exploratory tests, package caches, build
outputs, logs and test databases need explicitly scoped writable locations.

A new source/config/dependency revision invalidates old approvals as final
receipts. Follow-up review may focus on the changed area, but must explicitly
cover the new candidate and carry forward still-relevant findings. CI and the
required acceptance checks must be current. Test the integrated merge candidate
when the target branch changed. Bind release to the tested artifact or reverify
what is actually built/deployed, including material environment differences.

## Evidence capture

Collect each model invocation's identity, host version, available tools, session
ID and result directly from the invocation boundary where supported. Record
requested and returned model identity and any fallback. Do not rely on an LLM
writing its own provider name as independent proof.

The runner captures actual commands, exit statuses, test report paths/counts,
run times, relevant browser/API/storage observations and artifact identifiers.
Persist original outputs outside the implementer's write authority. Do not ask
for private chain-of-thought. Retain observable actions, concise decisions and
results, with secrets redacted and retention/access controls.

A narrative claim that a command ran is not a command receipt. A green exit code
alone is not proof that intended tests were collected and executed. Ensure the
expected acceptance IDs and mandatory check IDs have real results. Check for
zero tests, skips, cancelled jobs and unavailable tools.

Evidence categories should remain explicit: execution observed; agent judgement;
not verified. Distinguish mock/sandbox integrations from live integration checks.
Screenshots and demos support UX review but do not prove backend persistence,
authorisation or an actual external side effect.

## Gate policy

The readiness gate is executable logic, not an LLM voting decision. Require:

1. The approved contract version matches and material assumptions are resolved.
2. Every mandatory stage ran through an authorised adapter against the candidate.
3. All required acceptance outcomes and automatic checks actually passed.
4. Required reviews completed with no unresolved blocking findings.
5. Evidence is present, current, attributable and directly retrievable.
6. Protected control changes and baseline exceptions have valid separate approval.

Missing, stale, skipped, cancelled, unavailable or malformed required evidence
must block readiness or mark the run incomplete. Optional checks may be omitted
only according to the approved profile, visibly recorded. Existing unrelated
failures are not silently dismissed: carry an explicit approved baseline exception
and establish that the change introduced no relevant regression.

Publish the result using a designated trusted CI/GitHub identity. Restrict which
identity can satisfy the required check. Protect main, disable unnecessary bypass,
and restrict the implementing agent's credentials. Check that the repository's
plan and permissions support the intended controls. CODEOWNERS and prompts are
not sufficient unless the corresponding protection is actually enabled.

A source-of-check restriction alone does not make untrusted workflow code safe.
Separate candidate execution from privileged publishing and release operations.
Do not expose provider tokens or signing/publishing credentials to build scripts,
dependency install hooks or tests originating from the candidate.

## Review dispute handling

The orchestrator requests concrete reproduction or targeted independent analysis.
Do not require consensus or a fixed number of findings. Do not average review
scores. A credible unresolved blocker remains visible and blocks readiness until
resolved or explicitly risk-accepted by the authorised owner. Record rejected
findings with evidence and independent reassessment where material.

## Budget and outage handling

Starting proposal: one implementation, one review and one verification pass,
then up to two targeted repair cycles. This is a tuneable initial policy, not a
universal optimum. Set a run usage ceiling and explicit provider fallback policy.
If a provider is unavailable, retries are bounded; never silently convert absence
into approval. A pre-approved fallback is logged with its actual identity.

Allow parallel read-only review and behavioural checks on a frozen snapshot;
avoid overlapping writes. Independent implementation work is optional, not a
requirement to spawn more agents.

## Owner handover and release

Generate factual report fields from the receipts. Let the orchestrator explain
trade-offs but never overwrite factual failures. Provide acceptance coverage,
review findings, raw evidence references, preview/build ID, known limitations,
available usage data and a meaningful owner acceptance action.

Keep READY FOR OWNER ACCEPTANCE distinct from RELEASE AUTHORISED and DEPLOYED.
Run a post-deployment smoke check for the actual deployed version. For stateful
changes, a source-code revert is not a complete recovery plan; define the relevant
backup/restore or roll-forward method.

## Acceptance tests for the runner itself

Demonstrate that the gate blocks each of: a missing reviewer; no tests collected;
a skipped mandatory acceptance test; failed lint/build; a report for an old
commit; a different tested contract; a modified protected gate; unresolved
blocking review; an unapproved provider fallback; and an unavailable preview
required by the contract.

Also demonstrate legitimate successful delivery, an approved baseline exception,
a separately approved contract update, and a correctly reverified repair.
Seed a business-rule defect that the implementer's own tests miss and confirm the
independent acceptance check detects it. Include clean cases so the reviewer is
not rewarded for inventing problems. Do not claim enforcement is active until
these end-to-end tests and repository protections have been checked.
