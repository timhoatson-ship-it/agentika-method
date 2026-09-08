# Calibrate the workflow before expanding it

This is a practical pilot design, not a claim of statistical certainty.

Choose a small representative set of real changes and deliberately defective
patches: a business calculation, state persistence, authorisation, duplicate
submission, a UI flow, and a local refactor. Include correct changes. Add a
follow-up feature to test whether the resulting design is easy to extend.

Compare a strong single implementer with existing checks, the proposed independent
two-provider loop, and a three-provider variant. Hold task briefs, starting code,
required checks and approximate total budgets comparable. Preserve repeated runs
where affordable because one success or failure can be misleading.

Measure owner acceptance and real defect escape, unique confirmed review findings,
false alarms, repair cycles, end-to-end usage/cost, elapsed delivery effort and
follow-up-change difficulty. Do not select a reviewer based on how many comments
it produces, confidence scores or whether it agrees with another model.

An experienced independent engineer should adjudicate a sample of hard technical
findings, inspect the initial architecture and verify the gate/permission setup.
The owner validates intended behaviour and user experience. This is targeted
technical assurance, not a requirement for the owner to learn source-code review.

Keep a third model only if it contributes useful additional evidence or judgement
at acceptable cost. A useful supplemental reviewer can remain an on-demand
specialist rather than a dependency of every trivial change.

After a material model, runtime, skill, dependency or workflow update, rerun the
representative cases. Change one part at a time. Retire procedures that no longer
prevent observed failures. Turn recurring product bugs into regression tests;
turn only genuinely general lessons into persistent instructions.

At a substantial release, inspect system-wide dependency structure and business
rule duplication, not only individual diffs. Use a few realistic future-change
questions to evaluate maintainability; do not impose automatic rewrites merely
to reduce a numerical complexity score.
