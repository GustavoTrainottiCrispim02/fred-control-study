# Setup-stage assumption ledger — historical snapshot

**Milestone 01 update:** entries below preserve the initial scope. Current selected assumptions/ranges are now in [ASSUMPTIONS_AND_PARAMETERS.md](ASSUMPTIONS_AND_PARAMETERS.md). None is physically calibrated.

No physical model parameters have been selected. This ledger defines evidence status before numerical modeling, not a finished parameter table.

| Item | Current status | Implication / next check |
|---|---|---|
| Device access and measured runs | None confirmed | Laptop simulation is sufficient; no calibration or physical validation claim |
| Equal density, circular final section, approximately steady drawing | Candidate analyst assumptions | Derive and delimit in notebook 01 before implementation |
| Flow Q, pulling speed v, diameter d | Planned SI units: m³/s, m/s, m | No numerical operating point yet |
| Actuator and diameter lags | Candidate phenomenological structure | Time constants unselected and unmeasured |
| Additive diameter noise, measurement delay/dropouts | Proposed abstractions | Not a validated pixel/camera or device fault model |
| Diameter tolerance and actuator/slew limits | Unselected | Label assumed unless a real specification supports them |
| Dropout timeout/recovery and filter lag | Unselected design policies | Specify causally before stress experiments |
| Python version | Package permits 3.11+; host test recorded separately | macOS compatibility requires local checks; use 3.12 if already available |

At the physics milestone create ASSUMPTIONS_AND_PARAMETERS.md with one row per chosen value: symbol, meaning, SI value/unit, source/calibrated/assumed/synthetic-estimate status, reference or rationale, and sensitivity range. Synthetic estimation is never physical calibration.
