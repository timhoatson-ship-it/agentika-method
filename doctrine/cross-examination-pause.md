# Cross-Examination Pause

**Prevents:** a confident implementation that answers the wrong question, or a design whose risks nobody challenged before it hardened.

**Home:** on demand. Two places only: the verifier deriving its expectations from the contract before it reads any code or narrative (every change, but it costs nothing extra), and `/codex:adversarial-review --base <base>` focused on the risk area for changes with the High profile.

**From APH v0.5:** the pre-PR adversarial gate and the product-trust adversarial corpus. Their card selection becomes the focus text handed to the adversarial review; the corpus itself stays in v0.5 as reference.

**Measured by:** whether adversarial review on High changes produces findings the reviewer missed; if it never does over a quarter, it stays available but stops being required.

**Retired:** adversarial sweeps on every change; the Codex plugin's stop-review gate (documented by OpenAI as prone to long loops and usage drain).
