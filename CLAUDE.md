@AGENTS.md

## Claude Code

This section maps the working agreement to the tools in this repository. It adds no new rules.

- Read `PROJECT.md` before non-trivial work: commands, architectural map, enforced boundaries, invariants.
- Implementation: delegate with `/codex:rescue <task>` (Codex plugin) when installed. Otherwise implement directly and say so in the report; never present your own work as delegated.
- Freeze the candidate: commit, record the commit id, run the project checks on that commit before any review or verification starts.
- Independent review: delegate to the `reviewer` subagent (from the agentika-method plugin). Give it only the approved change contract, the base ref, the candidate commit id and `PROJECT.md`. Do not pass it your summary of the implementation.
- Behavioural verification: delegate to the `verifier` subagent with the same inputs. It derives expectations from the contract before it reads any code.
- Review and verification may run in parallel on the same frozen commit. After any repair, freeze a new commit and rerun the affected stages; an earlier verdict does not cover new code.
- High-risk work (security, data migration, money, permissions): add `/codex:adversarial-review --base <base>` focused on the risk area.
- Do not enable the Codex plugin's stop-review gate. Use explicit, bounded reviews.
- Report with the owner report template. Keep Observed, Judged and Not verified separate. If this repository does not call the Method gate, say that results are agent-reported.

Subagents share this checkout and this session's permissions: fresh context and separate judgement, not enforcement. Technical readiness is decided by the `delivery-gate / evaluate` check where it is configured, not by this session.
