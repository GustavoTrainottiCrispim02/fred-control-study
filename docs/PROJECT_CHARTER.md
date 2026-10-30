# Project charter

**Reliable Fiber-Diameter Control Under Sensor Noise and Delay: A Reproducible Simulation Study Inspired by MIT FrED.**

Investigate how noise, feedback delay and missing measurements change simulated diameter regulation and whether a causal low-pass sensing improvement helps a fairly tuned PI baseline. Start with fixed-command open loop and PI; add filtered PID only with a clear reason. Flow changes are disturbances; pulling speed is the control input. No lab access is required.

The minimum study comprises notebooks 00–05, shared code, meaningful simulator verification, a short scientific report, four to six useful figures, a two-page meeting brief and a five-minute walkthrough. Notebook 06 is conditional on completing the core and justifying an estimator question. All except notebook 00 are currently planned.

Claims must stay within evidence: a reduced-order assumed plant, no physical calibration/validation, no hardware deployment, no established collaboration and no assessed novelty yet. Replicates quantify simulation variability, not real-device uncertainty. A trade-off or null improvement is a useful outcome.

Each milestone ends with completed items, executed verification, concepts Gustavo should explain and one next action. The complete user instructions remain in USER_PROJECT_BRIEF.md.
