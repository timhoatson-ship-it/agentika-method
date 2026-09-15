# Project facts

<!-- Keep under 75 lines. -->

## What this is
The Agentika Method repository: the working agreement (`install/`), the `reviewer` and
`verifier` subagents, two commands, the templates, the ledger, the doctrine, and the
completion gate (`gate/`). It is also the gate's first target: pull requests here are
gated by `delivery-gate / evaluate` once CHG-000 lands. "Working" means the gate blocks every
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
| PRs carrying the caller workflow are evaluated by the Method gate (`delivery-gate / evaluate`); every PR to `main` once the caller lands on `main` (PR #2) | `.github/workflows/delivery-gate.yml` calling `gate.yml` pinned by SHA |
| Changes to the gate, workflows, instruction files, subagent briefs, plugin sources and `.claude/**` need separate owner approval | gate rule 6 (G9) with `gate/gate-config.json` `protected_paths`; `.github/CODEOWNERS` for review routing |
| `delivery-gate / evaluate` required on `main`; cancelled never satisfies it; a skipped evaluate is prevented by `gate.yml`'s evaluate job (`needs: checks`, `if: always()`) and by the caller job carrying no condition (A4) | branch protection — the owner's action, not yet configured |

## Product risk (once per product)
- High-risk claims: "reviewed and verified" is true for the exact head commit.
- Data boundaries: n/a (no product data).
- Permission boundaries: only the owner's authenticated GitHub account approves contracts.
- External side effects: none; the gate's verdict is its own job's conclusion.

## Known limitations and pre-existing failures
- Review, verify and adversarial receipts are agent-reported PR comments in v0; only the checks receipt is runner-produced. After posting receipts, refresh the check with a PR edit, the `gate-change-approved` label, a review event, or "Re-run all jobs"; posting a PR comment does not trigger a new run.
- The checks receipt records candidate-authored results; their honesty is not proven.
