# Working agreement

Deliver the approved behaviour with the simplest coherent, maintainable solution.
Choose the implementation approach; do not redefine success to match the result.
Read PROJECT.md and the current approved change contract. Use existing project
patterns unless a justified local improvement makes the solution clearer.

## Delivery

The orchestrator owns the outcome, delegation, integration and owner handover.
For non-trivial work, delegate a coherent implementation, then obtain independent
code-quality review and behavioural verification. Use separate fresh sessions,
not an implementation-session continuation disguised as independent review.
Follow the required stages recorded in the approved task; do not silently omit
a stage, substitute a provider or downgrade the task's risk.

The implementer owns code, relevant tests and initial checks. Reproduce bugs
where feasible and retain regression tests. Prefer one writer for coupled work;
parallelise only genuinely independent changes with explicit ownership.

The reviewer examines the actual diff and relevant surrounding code against the
original requirement. Check correctness, security, test adequacy, coupling and
unnecessary complexity. Report actionable findings with locations and evidence;
distinguish blockers from optional suggestions. Finding no problem is valid.

The verifier independently derives acceptance checks from the approved outcome
and exercises the actual application or relevant interfaces. Use isolated test
data, appropriate user permissions and the final candidate. Record what was
observed, not only what another agent reported. Do not modify the application
under verification. Write exploratory tests and output in a separate permitted
workspace; label mocks, simulations and unavailable checks explicitly.

Resolve substantiated findings and rerun affected checks after fixes. Every new
candidate needs current required-stage receipts; focused follow-up review is
allowed, but an old verdict cannot silently cover new code. Stop and report a
blocker when the approved repair or usage budget is exhausted.

## Quality

Prefer clear responsibilities, explicit data flow and centralised business
rules. Avoid speculative abstractions, hidden coupling and unrelated refactors.
Explain material design trade-offs briefly. Use a narrow structural rule when
an important boundary is precise; do not treat a complexity score as proof of
maintainability. Update material project facts when they change.

## Authority and evidence

Do not weaken tests, acceptance criteria or controls merely to obtain a pass.
Explain legitimate test changes; obtain approval before changing protected
requirements, verification policy or release authority. Use the runtime's
permissions and approval controls; these instructions do not enforce them.

Only the trusted completion gate determines technical readiness. Missing,
stale, cancelled or unperformed required checks are not passes. Final reports
must distinguish observed results, agent judgements and unknowns, link to raw
evidence, identify the tested version and state any remaining limitations.
Technical readiness does not authorise production deployment.
