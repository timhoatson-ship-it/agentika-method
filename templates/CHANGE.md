# Change contract — [short title]

Contract ID: [CHG-###] · Version: [1] · Status: Draft / Approved / Superseded
Source plan: [link to the plan section, issue or PR this comes from]

<!-- The agent may draft this. The owner approves the business meaning, not the code.
Approval is a recorded owner action (issue or PR comment, review approval, signed message).
A file that says "approved" is not approval. Once approved, the contract is frozen: agents may
propose changes; a change needs a new version and a new approval. Keep one authoritative copy —
this file, or an approved issue, not both. -->

## 1. What we are delivering
- User: [who performs this]
- Problem: [what is wrong or missing today]
- Observable outcome: [what they can now do or see, in plain language]

## 2. What counts as success — acceptance examples
<!-- Concrete situations with agreed results, including the important failure and boundary cases.
Each has an ID; the verifier reports one observed result per ID. Write these in your language,
not the implementer's. -->
| ID | Situation | Agreed result |
|---|---|---|
| A1 | [normal case] | [exact expected result] |
| A2 | [repeat / retry / double submission] | [no double effect] |
| A3 | [persistence: fresh session or reload] | [state still correct] |
| A4 | [unauthorised user] | [denied; nothing changed] |
| A5 | [invalid or missing input] | [clear error; nothing changed] |

## 3. What must remain true
- Business invariants: [e.g. stock never negative; totals reconcile]
- Permissions: [who may do this; who must not]
- Architectural boundaries: [the ones in PROJECT.md this change touches]
- Design and UX expectations (customer-facing work): [approved reference, screen sizes, empty/loading/error states, accessibility]

## 4. Out of scope
- [Explicit exclusions: what an eager implementer might otherwise "helpfully" add]

## 5. Evidence required
- Automated: [existing checks that must pass; new tests expected for A1–A5]
- Behavioural: [which examples must be exercised on the running application; browser evidence where UI is involved]
- Integration: [live or mocked — state which]
- Demonstration: [preview URL or short recording, if the owner needs to try it]

## 6. Authority granted
- Implementation freedom: choose the approach; justified local refactors allowed; use existing patterns unless a local improvement is clearer.
- Separate approval needed before: material scope change · destructive data operations · [new dependencies] · any change to protected checks, acceptance meaning or release configuration.
- Release: technical readiness does not authorise deployment. Release is a separate owner decision.

## 6a. Parapet (High-risk profile only)
<!-- From APH's capability-safety record. Fill once per risky change; this records how granted authority is bounded, it does not grant it. -->
- Power granted: [what the implementer may touch that it normally may not]
- Possible harm: [what goes wrong if misused]
- Parapets: [the fences in place — permissions, protected paths, synthetic data, no production credentials]
- Forbidden: [actions and paths that stay out of reach]
- Proof required before acceptance: [the observed evidence that the harm did not occur]

## 7. Delivery profile
- Risk: Trivial / Standard / High (security, data migration, money, permissions)
- Required stages:
  - Trivial: implement → checks → one independent review → brief report
  - Standard: implement → freeze → independent review + verification → repair → gate → report
  - High: Standard plus adversarial review and specialist scrutiny of the risk area
- Repair budget: [2 targeted cycles] · Usage ceiling: [if any]
- Providers: [orchestrator / implementer / reviewer / verifier, and approved fallbacks]

## 8. Approval
- Approved by: [owner] · On: [date] · Where: [link to the recorded action]
- Assumptions resolved before approval: [list, or "none"]

---

### Worked example (illustration only — delete when using the template)

**Record a pallet dispatch reliably.** User: site admin. Problem: dispatches are recorded by hand and stock drifts. Outcome: an authorised user records a dispatch and stock is reduced once.

| ID | Situation | Agreed result |
|---|---|---|
| A1 | Stock is 100 pallets; an authorised user dispatches 40 | Stock shows 60; a dispatch record exists with user, time and quantity |
| A2 | The same dispatch is submitted again after a dropped connection | Stock stays 60; only one dispatch record exists |
| A3 | The user closes the browser and signs in again | The dispatch and the balance of 60 are still there |
| A4 | A user without access to that site tries it | Denied; stock unchanged; nothing recorded |
| A5 | Quantity of 0, or 140 when 100 are on hand | Rejected with a clear message; stock unchanged |

Must remain true: stock never negative; every stock change goes through the shared transaction helper. Out of scope: carrier details, dispatch status changes. Evidence: tests for A1–A5; A1–A4 exercised in the browser on the preview; database balance checked directly. Risk: Standard.
