# Project facts

<!-- Keep under 75 lines. -->

## What this is
The Agentika Method repository: the working agreement (`install/`), the `reviewer` and
`verifier` subagents, two commands, the templates, the ledger, the doctrine, and the
completion gate (`gate/`). It is also the gate's first target: pull requests here are
gated by `delivery-gate` once CHG-000 lands. "Working" means the gate blocks every
G2–G10 and G13 situation and passes G1, G11 and G12, on real pull requests.

## Setup
- Python 3.12+; gate runtime uses only the standard library.
- `python3 -m venv .venv`
- `.venv/bin/python -m pip install -r requirements-dev.txt` (pytest and ruff only).
- CI executes candidate commands in a Python 3.12 Docker container on an Ubuntu runner.

## Checks (must pass before a candidate is frozen)
- Build: n/a (Python scripts).
- Lint: `.venv/bin/ruff check .`
- Type-check: n/a (no separate type checker).
- Tests: `.venv/bin/python -m pytest -q --junitxml=reports/junit.xml`.
  G1–G13 are the acceptance examples; see `gate/CHG-000-completion-gate-v0.md`.

## Architectural map
- The gate is a reusable GitHub workflow plus one small evaluator script. It reads CI
  artefacts and the GitHub API from a clean checkout; it defends nothing locally.
- Instruction files (`install/`) are copied verbatim to the root of this and every target repo.

## Enforced boundaries
| Boundary | Enforced by |
|---|---|
| [none yet — branch protection and the gate call are stage 1 deliverables] | — |

## Product risk (once per product)
- High-risk claims: "reviewed and verified" is true for the exact head commit.
- Data boundaries: n/a (no product data).
- Permission boundaries: only the owner's authenticated GitHub account approves contracts.
- External side effects: publishes a check on GitHub; nothing else leaves the system.

## Known limitations and pre-existing failures
- Until CHG-000 lands, all delivery results in this repository are agent-reported.
