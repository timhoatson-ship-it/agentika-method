# Retire

**Prevents:** the Method growing back into a harness — each good idea acquiring its own document, each incident a permanent rule.

**Home:** a cadence, recorded in `ledger/COMPONENTS.md`. At every milestone (or every twenty changes, whichever comes first): for each component, name the observed failure it prevented or the seeded defect it caught; name the cheapest mechanism that would do the same; read its cost per session and per change. A catcher with no substantiated catch in twenty changes drops to on demand. On demand not invoked in a quarter retires here, to doctrine. A fence is kept unless it blocks legitimate work, and is proven by the gate's own tests rather than by catches. Remove one component at a time and observe, never several at once.

**From APH v0.5:** the evolution-safety check and the harness-eval-evolution skill were this idea in heavier form. The `evals/` cases (48 in factory-loop) become the seeded-defect set in `CALIBRATION.md`.

**From the GPT-6 conversation:** the two questions — "what observed failure does this prevent, and could a simpler mechanism prevent it just as well?" and "is this a recurring problem worth addressing permanently, or a one-off mistake we are about to turn into permanent overhead?"

**Measured by:** the ledger having a dated review at each milestone; the instruction layer staying under 150 lines; the gate staying under its size target.

**Retired at the first review:** the skill chain, forty checks, exec-plans, workpads, dispatch packets, the heartbeat contract, mutation and semantic-stability schemas, complexity thresholds as gates, agent-authored approvals, local filesystem hardening.
