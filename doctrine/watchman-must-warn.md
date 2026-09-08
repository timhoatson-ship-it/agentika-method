# Watchman Must Warn

**Prevents:** a credible blocker being softened, deferred or omitted so the work can be called done; a budget-exhausted loop declaring success.

**Home:** one line of instruction ("stop and report a blocker when the approved repair or usage budget is exhausted"; "do not silently reject an unresolved credible blocking finding") and gate rule 4: any finding with severity Blocker and `resolved: false` blocks readiness. The orchestrator may argue a finding down only with reproduction or targeted evidence, recorded in the report.

**From APH v0.5:** the enforcement-mode lesson that a green job conclusion alone is insufficient — the gate must read its own rule results. The pre-PR statuses ready / risky / blocked / not_proven, of which "not proven" is INCOMPLETE and never READY.

**Measured by:** gate test G8; the count of Blockers rejected by the orchestrator that an independent reassessment later upheld (should be near zero).

**Retired:** notification-policy and stale-worker-recovery checks as documents; the heartbeat orchestration contract.
