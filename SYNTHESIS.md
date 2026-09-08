# Synthesis — "Designing Agentic Coding Loops"

ChatGPT (GPT-6 Pro), 8 September 2026. Two research passes (4 min and 10 min). Synthesised by Claude the same day.

## What you asked

1. As models get more capable, what is the absolute minimum I should put in a repository — is a concise `AGENTS.md` enough, are skills still needed — and can the working loop (orchestrator → implementer → review → verification) be instructed rather than enforced, with an agent acting as verifier instead of a verifier tool in the repo?
2. If I use different providers for different roles (Claude orchestrating, Codex implementing, Grok reviewing or verifying), with a change contract, CI and lint, and freedom for the agents to reach the outcome — is that better? And as an owner who does not read code, how do I get a machine witness that the work was actually done?

## The answer in one line

Stop controlling the agent's process. Give it autonomy within clear boundaries and check the result with independently obtained evidence. Markdown for judgement and procedure; executable controls for the things that must not depend on judgement.

## The conclusions that matter

1. **Your instinct is supported, with a condition.** Reduce procedural overhead, not useful feedback or genuine boundaries. GPT cited Anthropic's harness experiments (stronger models let them drop sprint structure and reduce evaluation frequency, but simplifying everything at once initially lost performance — remove components one at a time), a study finding repository context files did not generally improve issue resolution while adding roughly 20% inference cost, and OpenAI's harness-engineering account (a short entry document plus mechanically enforced architectural boundaries). Its own caveat: those benchmarks do not measure maintainability or governance, and none of them test your exact pipeline.
2. **More capable is not more deterministic.** The target is not "the agent always takes the same steps". It is "different reasonable approaches still produce an acceptable, verifiable result". Training does not know your business behaviour, your accepted compromises or your project boundaries. Those inputs stay valuable; procedure mostly does not.
3. **APH is solving two problems and should be split.** (a) A development workflow that helps a capable agent build good software and notice its mistakes. (b) An authority-and-assurance system that establishes what was permitted, whether evidence is authentic and current, and whether controls can be bypassed. (b) can legitimately need machinery. Every task should not carry all of (b) to get the benefit of (a). This is the most useful cut before deciding what to keep from v0.5.
4. **The minimum.** One short `AGENTS.md` (loop, boundaries, definition of done), `CLAUDE.md` importing it, `PROJECT.md` for facts and commands. Executable feedback: the existing build, lint, type-check, tests and a way to exercise the application. Permissions: the runtime's own sandbox and approval settings plus merge and deploy controls. Roles: native delegation. Skills: zero to start; add one only when it carries a genuinely reusable procedure. A skill is a procedure, not an agent — naming one "verifier" creates no verification. Inclusion test for any instruction: does it tell the agent something important it cannot reliably infer from the task, the code or the tools?
5. **The loop.** Approved contract → implementation → frozen candidate (a commit id) → independent review and behavioural verification, in parallel, on that commit → targeted repair (start with a budget of two cycles) → completion gate → owner acceptance → release authorised (separate) → deployed → smoke check. Trivial changes take a shorter path; security and architectural work get more scrutiny.
6. **Four responsibilities, not four permanent agents.** Orchestrator owns the outcome, delegates coherent work, resolves findings on evidence — never by vote, never by counting comments. Implementer owns code, tests and initial checks; "smallest coherent solution", not smallest diff; justified local refactors allowed. Reviewer starts fresh with the requirement, the diff and the surrounding code; covers correctness, security, regression, tests and maintainability; may find nothing; is never told to find at least N issues. Verifier derives expectations from the contract before reading the implementer's story and exercises the application; a toast, a screenshot or a 200 response is not proof of a persisted side effect; a check that cannot run is NOT VERIFIED, not PASS.
7. **Cross-provider is one ingredient, not the foundation.** What matters more: independent expectations, independent investigation, independent evidence and authority. The diversity evidence comes from reasoning benchmarks; a multi-agent scaling study's small software subset got worse under every multi-agent configuration; LLM-judge studies show presentation cues sway verdicts. Start with Claude orchestrator, Codex implementer, fresh Claude reviewer, fresh Claude verifier. Trial Grok in the reviewer seat and keep it only if it finds unique useful issues at an acceptable false-alarm rate and cost. Anthropic → OpenAI → Grok is a candidate to measure, not a formula.
8. **Maintainability without a score.** Three mechanisms: a short architectural map (where responsibilities live and why); a few executable structural rules where a boundary is precise (forbidden imports, a single authorisation path); and a reviewer asked "where would a realistic follow-up change belong, and what here would make it unusually hard?" Complexity and coverage numbers direct attention; they are not proof. Add a system-level architecture review at milestones, because per-change review never looks at how the whole fits together.
9. **The machine witness.** Instruction loading is not enforcement. A small trusted runner — an ordinary program or CI workflow that reasons about nothing — launches the stages, captures commands, exit codes, test counts and browser evidence, and records status outside the implementer's write authority. The gate is executable logic: contract version matches; every required stage ran against the current candidate; required outcomes passed; no unresolved blockers; evidence present, current and attributable. Missing, stale or skipped evidence means blocked or incomplete, never "probably fine". GitHub can treat skipped and neutral checks as passing for branch protection, so the workflow's own gate must confirm checks actually executed. The implementer cannot alter the gate, bypass protection or grant its own release. Observed, judged and not-verified stay separate. A review from another vendor's model is cross-model peer review under your workflow, not an independent audit by that company.
10. **What you receive.** One report: status, what was delivered, one row per acceptance example with result and evidence, issues found and fixed, quality judgement, limitations, a preview to try, traceability. Your decisions: is this the outcome I intended, does the demonstrated experience make sense, are the limitations acceptable, do I authorise release. For important products, one targeted human engineer's review of the architecture, permission setup and release process — checking the machinery your assurance depends on.

Then: test the gate deliberately before trusting a green report; calibrate the review arrangement on representative changes (`CALIBRATION.md`); rerun after model or runtime upgrades; remove components one at a time so you can see what each one was doing.

## What this means for APH v0.5 and the Agentika Doctrine

Keep the ideas. Stop making the machinery the default.

- **Honest Scales** survives intact as the evidence categories (observed / judged / not verified) and "a check that cannot run is NOT VERIFIED". It is the spine of the owner report and of the gate.
- **Parapet-before-Power** becomes the trust boundary in `host/RUNNER_SPEC.md`: declare what the implementer cannot touch — gate, contract, evidence store, protection — and enforce it with real permissions, not Markdown.
- **Watchman Must Warn** becomes "a credible unresolved blocker stays visible; the orchestrator cannot erase it to finish".
- **Counsellors' Quorum** becomes independent review plus verification, with an explicit correction: plural assessment, but no voting, no averaging and no required number of findings. Disagreements are settled by reproduction or targeted evidence.
- **Cross-Examination Pause** lives in the verifier forming expectations before it reads the implementer's account, and in `/codex:adversarial-review` for high-risk work — on demand, not on every change.
- **Memorial Stones** stay, with a stricter filter: recurring product bugs become regression tests; only genuinely general lessons become persistent instructions.
- **Retire as defaults:** the umbrella → controller → specialist skill chain; policy, workflow, quality and evidence documents loaded into every session; complexity thresholds as gates; agent-authored "approved" files treated as approval.
- **Do not dismantle APH on the strength of one conversation.** Trial the thin version on one ordinary repository beside the full workflow and measure (`CALIBRATION.md`). Check what the agent actually receives: a global `~/.claude/CLAUDE.md`, nested files, `.claude/rules/` and auto-invoked skills can quietly reload the old workflow and make the "thin" trial nothing of the sort.

## Where I would add to, or push back on, GPT's answer

- **The pack it gave you is documents.** The accountability it describes lives in the runner and gate, which it (correctly) did not build. Until that exists, the loop is instructed and reported, not enforced. That is fine for a trial; just never describe it as enforcement, to yourself or to anyone you show it to.
- **Claude Code's own documentation says the same thing.** `CLAUDE.md` is context; hooks and permission settings are enforcement. When the gate is built, hooks (`PreToolUse`, `Stop`) are the native mechanism for "must happen" and "must not happen". The `tools` limits on the two subagents in this pack are guards, not security boundaries — a subagent shares the checkout and your session's permissions.
- **I verified the tooling GPT relied on as of today:** the `@AGENTS.md` import, project subagents in `.claude/agents/`, and the Codex plugin for Claude Code (`/codex:rescue`, `/codex:review`, `/codex:adversarial-review`), including its own warning that the optional stop-review gate can loop and drain usage. I did not independently read the three research papers; their claims are as GPT reported them, and the links are in `SOURCES.md`.
- **The highest-leverage artefact for you is the change contract.** Acceptance examples written in your language (stock 100, dispatch 40, balance 60, a retry does not double-count) are what make the verifier independent of the implementer. Spend your attention there, not on process rules. GPT said this; I would say it louder.
- **One tension to expect.** "Smallest coherent solution, justified local refactors allowed" beside "no unrelated refactors" is a judgement the reviewer will police, and early on there will be disputes. Settle them with the follow-up-change question, not with a new rule.
- **The file names in the download were scrambled.** Every file's content had a different file's name. I have restored them from content (see the README table) and written the three files that were missing from the upload: `PROJECT.md`, the change contract and the owner report.

## What is in this pack

| Path | What it is | Origin |
|---|---|---|
| `README.md` | Status, layout, install, first change | Rewritten by Claude from the ChatGPT README |
| `SYNTHESIS.md` | This document | Claude |
| `CALIBRATION.md` | How to test the workflow before expanding it | ChatGPT |
| `SOURCES.md` | Research and documentation behind the proposal | ChatGPT |
| `repo/AGENTS.md` | The working agreement, read by Codex and Claude Code | ChatGPT, unchanged |
| `repo/CLAUDE.md` | Imports `AGENTS.md`; maps the loop to Claude Code tooling | ChatGPT import line plus a Claude Code section by Claude |
| `repo/PROJECT.md` | Project facts template | Claude (missing from upload) |
| `repo/.claude/agents/reviewer.md` | Fresh-context independent reviewer subagent, read-only | Claude, from `host/ROLE_BRIEFS.md` |
| `repo/.claude/agents/verifier.md` | Fresh-context behavioural verifier subagent | Claude, from `host/ROLE_BRIEFS.md` |
| `templates/CHANGE.md` | Change contract template with a pallet-dispatch example | Claude (missing from upload) |
| `templates/OWNER_REPORT.md` | Owner delivery report template | Claude (missing from upload) |
| `templates/examples/CHANGE-completion-gate-v0.md` | Filled contract for building the gate | Claude |
| `host/ROLE_BRIEFS.md` | Role prompts for a host or runner | ChatGPT |
| `host/RUNNER_SPEC.md` | Trusted runner and completion gate specification | ChatGPT |

## First week

1. Pick one ordinary product repository — not the harness itself. Copy `repo/` in. Fill `PROJECT.md` or link existing docs. Install the Codex plugin. Confirm with `/context` and `/agents` that only the thin set loads.
2. Write one change contract for a real, small feature. Approve it with a recorded action.
3. Run the loop once. Read the report. Try the preview. Note every line marked NOT VERIFIED or Judged where you expected Observed — that list is the specification for the gate.
4. Build the gate under this loop, using `templates/examples/CHANGE-completion-gate-v0.md` as the contract. Do not trust a green report until G1–G13 exist and run.
5. Calibrate (`CALIBRATION.md`) before adding Grok or anything else.
