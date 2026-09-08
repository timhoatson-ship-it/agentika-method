# Project facts

<!-- Fill the bracketed items once. Link to existing accurate documentation rather than duplicating it.
Keep this under 75 lines. If something only matters in one part of the codebase, put it in a
path-scoped rule (.claude/rules/) or a skill instead of here. Inclusion test for every line:
"Does this tell the agent something important it cannot reliably infer from the task, the code or the tools?" -->

## What this is
[One paragraph: who uses it, what problem it solves, what "working" looks like for them.]

## Setup
- [Setup command(s), e.g. `npm install`, `pip install -r requirements.txt`]
- [Local services or environment variables needed, and where sample values live — never real secrets]

## Checks (must pass before a candidate is frozen)
- Build: [command]
- Lint / format: [command]
- Type-check: [command, or "n/a"]
- Tests: [command] — [where tests live; how to run a single file]
- [Security or dependency check, if any]

## Run and exercise the application
- Start: [command] → [URL]
- Test data and user roles: [how to get an authorised user and an unauthorised user; synthetic data only]
- Behavioural smoke test: [the 3–5 user actions that show the application is alive]
- Preview / staging: [how a candidate gets a preview URL, if it does]

## Architectural map (where responsibilities live, and why)
<!-- 3–8 lines of direction, not a directory tour. The "why" is what stops an agent from working around it. -->
- [e.g. The interface displays and collects; it holds no business rules.]
- [e.g. Business rules live in `src/services/`; one rule, one home.]
- [e.g. All stock changes go through the shared transaction helper in `...` so they are atomic and logged.]
- [e.g. Authorisation is decided in one place (`...`); routes never check roles inline.]

## Enforced boundaries
<!-- Only rules that are precise, important and actually enforced. Say what enforces each one.
A boundary that is written here but enforced by nothing is a preference, not a boundary. -->
| Boundary | Enforced by |
|---|---|
| [e.g. `ui/` must not import `db/`] | [lint rule / dependency check / CI job] |
| [e.g. protected operations must call `requireRole()`] | [test / static check] |

## Product risk (once per product)
- High-risk claims the product makes: [e.g. stock balances are correct; invoices reconcile]
- Data boundaries: [tenant / site / role isolation that must hold]
- Permission boundaries: [who may do what; where it is enforced]
- External side effects: [emails, payments, webhooks, exports — anything that leaves the system]

## Business invariants
<!-- Things that must stay true regardless of the change. These become standing acceptance examples. -->
- [e.g. Stock is never negative.]
- [e.g. A dispatch is counted once, however many times the request is retried.]

## Known limitations and pre-existing failures
- [Anything currently failing or flaky, with the approved baseline exception reference, so it is not mistaken for a regression]

## Further reading
- [Design notes, ADRs, API reference — only where accurate]
