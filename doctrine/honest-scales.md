# Honest Scales

**Prevents:** a report that reads as green while a required check failed, was skipped, or never ran; a claim that got stronger while the proof got easier.

**Home:** instruction and gate. In context it is three words — observed / judged / not verified — and one rule in `AGENTS.md`: missing, stale, cancelled or unperformed checks are not passes. In the gate it is rules 3, 5 and 7: tests collected, required acceptance IDs observed as PASS, an unavailable provider never converted into a pass.

**From APH v0.5:** Golden principle 6 ("a green suite is proof, not a verdict") and 11 ("not accepted if proof became easier while the claim became stronger"); the proof-label taxonomy's rule of one label per evidence axis, PROOF or NOT_COVERED, never blended; the claim-channel question "what would make this claim false, and what evidence proves it". The taxonomy's twelve labels collapse to three categories plus an evidence-type column in the owner report.

**From APH Lite:** the four proof labels and four outcomes in `models.py`; the honest coverage statement itself, which is the discipline applied to the harness.

**Measured by:** gate tests G3, G4, G10, G13; the number of report rows marked NOT VERIFIED that the owner later found mattered (should trend to zero as the verifier's environment improves).

**Retired:** the twelve-label taxonomy as a document agents read; the trace schema as the way to record it.
