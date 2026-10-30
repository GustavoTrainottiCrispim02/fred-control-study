# Instructions for future work in this checkout

Read PROJECT_CONTEXT.md, DECISIONS.md, RESEARCH_LOG.md, NEXT_STEPS.md and the project brief in docs/USER_PROJECT_BRIEF.md before changes. Preserve unrelated files and environments. Implement one manageable milestone at a time and update context after substantive changes.

State what was executed, where it ran, what passed and what remains untested. Never represent host execution as execution on Gustavo's Mac. This is an uncalibrated simulation project with no device access or real measurements. Separate verification from physical validation and hypotheses from results. Use primary sources, distinguish metadata/abstract from methods review, and record device version and commit only when actually inspected.

Derive assumptions and SI units before plant implementation. Reject invalid physical states explicitly. Keep true state outside the controller interface. Define acquisition/arrival/control event order and dropout recovery; enforce causality and actuator limits. Use shared pre-generated named random streams for paired controllers. Tune only on development data. Freeze evaluation protocol/settings/seeds before evaluation, retain failures and null findings, and label synthetic outputs.

Use editable src layout without sys.path patches. Future simulator tests must check independent analytic cases, direction, timing, causality, actuator limits, missing data, deterministic replay, metrics and convergence. Run notebooks from fresh kernels. No empty future notebooks, optional virtual sensor before core completion, unnecessary architectures, RL/CFD/FEA, claims of originality, or public publication/contact without explicit instruction. Do not choose a license or modify the alloy project. No agent delegation is requested.
