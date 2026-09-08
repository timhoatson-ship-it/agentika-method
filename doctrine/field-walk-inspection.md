# Field-Walk Inspection

**Prevents:** approving diffs one at a time while the running product and the overall structure quietly degrade.

**Home:** two places. Per change, the verifier exercises the running application as the intended user and checks resulting state directly, with browser evidence (traces, screenshots, a Playwright report attached to the PR) where UI is involved. Per milestone, a system-level walk: dependency structure, duplicated business rules, and a few realistic future-change questions — an on-demand session, not a per-change stage.

**From APH v0.5:** the visual QA founder report (`project_visual_qa`, desktop and mobile screenshots) and the playwright-design-qa check. From cleanclaudedev: the e2e preview workflow that uploads screenshots and the HTML report as PR artefacts a non-technical reviewer can open. Both fold into the verifier's evidence path.

**Measured by:** acceptance rows with category observed rather than judged; owner-reported surprises after acceptance (the number should fall as the walk catches them first).

**Retired:** visual QA as a separate mandatory stage with its own labels; the milestone walk as a scheduled ritual rather than a decision at each release.
