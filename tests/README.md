# Verification tests

Milestone 01 adds test_equilibrium_physics.py: independent circle-area/scaling identities, conservation reconstruction, derivative checks, local approximation error, feasibility ordering and invalid-input rejection. Run `python -m pytest -q` from the activated project root. These checks verify equilibrium code, not physical validity or a transient simulator.

At milestone 02 add independent checks for transient equilibrium, step direction, analytic simple cases, acquisition/arrival alignment, causality, limits, missing data, deterministic replay and convergence. Add metric checks when metrics exist. No transient simulator tests or controller-performance pass counts are claimed yet.

Milestone 02 adds test_simulator.py: independent exponential/coupled reference checks, timing/causality, command limits, stale-data handling, replay/stream isolation, explicit failures and convergence. The combined suite has 34 passing host checks as recorded in reports/VERIFICATION_02.md. These verify an assumed implementation, not physical behavior. Metric and tuned-controller checks belong to later milestones.

Milestone 03 adds PI recurrence/sign, causal command tracking, integral freeze/recovery alignment and independent irregular-time metric checks. The combined host suite has 49 checks. Read reports/VERIFICATION_03.md for evidence and limits. Compilation and fresh notebook execution also exercise the development orchestrator.

Milestone 04 adds independent EMA/difference-equation, duplicate acquisition, timing/metadata, stale reset, causal prefix, phase/variance, bypass-equivalence and scenario-isolation checks. Combined host suite count is 62; see reports/VERIFICATION_04.md for evidence/limits.

Milestone 05 adds test_evaluation.py: independent exponential references in both dead-zone directions, in-band hold/default-law behavior, invalid settings, unseen-trace replay and physical-time input equivalence across dt, frozen-file mutation/overwrite detection, explicit failure thresholds/unknown classifications, command-bound checks, failed-pair aggregate retention and intentional invalid-flow partial-log retention. The combined host suite has 73 checks. The freeze guard prevents executing changed scientific inputs silently; it is not external preregistration or physical validation.

Optional 06 adds test_virtual_sensor.py: independent delayed-correction exponential and model-propagation quadrature references; duplicate/cap/recovery/timestamp rules; invalid settings; replay independent of true-state/flow fields and future observations; unobserved-flow counterexample; zero coverage/failed-prefix retention; independent new seed streams; separate freeze guard. Combined host suite: 86 passing checks. These verify causal assumed-model computation, not physical estimation accuracy or satisfactory regulation.
