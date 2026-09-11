# Parapet before Power

**Prevents:** an agent that can implement also being able to change the gate, approve its own contract, bypass branch protection or grant its own release.

**Home:** fence, set once at install and confirmed by the gate. It is not a per-session check and not prose an agent reads. It is: the gate in a separate repository pinned by version; branch protection requiring `delivery-gate / evaluate` from that source; owner approval recorded as a GitHub action; Claude Code `permissions.deny` for protected paths; subagent tool limits; and gate rule 6 (changes to the gate call or protection files need a separate owner approval).

**From APH v0.5:** the capability-safety record — power granted, possible harm, parapets, forbidden actions, proof required. It survives as a block in the change contract's High-risk profile, filled once per risky change, not per session.

**From APH Lite:** the proof that a local filesystem cannot be a boundary against a same-UID actor (the Q39 accepted platform boundary). This is why the parapet moved to GitHub. Lite's descriptor anchoring, snapshot cleanup and PATH sealing are not ported: the gate never reads a developer's filesystem, so there is nothing to defend there.

**Measured by:** gate tests G6, G7, G9; the permission baseline being present in each installed repository (`/agentika-method:check`).

**Retired:** the local path-policy engine; the pre-commit hook as the boundary (it may remain for speed); the idea that a Markdown rule about forbidden paths is a control.
