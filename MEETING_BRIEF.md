# Two-page meeting brief

Editable companion to output/pdf/MEETING_BRIEF.pdf. All outcomes are simulated.

Fiber-diameter control
under imperfect sensing

Discussion brief | Gustavo Trainotti Crispim | Synthetic laptop study
Prepared October 29, 2026. No device data, affiliation or meeting is assumed.

The question and the result

When does causal smoothing help a fixed PI baseline under noise, delay, dropouts and model mismatch? Filtering reduced command movement, but tracking benefits depended on the scenario. **Neither controller met the assumed regulation target.**

What was fixed before evaluation

Scientific code, settings, six scenarios, eight independent seeds and failure rules were hashed before runs (2026-10-30 03:50:40 UTC). There were **96 primary runs / 48 pairs**, plus two predeclared half-step checks. Each pair shared exogenous noise, flow and validity traces. No retuning followed results.

PI kp=0.5, ki=0.125/s, kaw=2/s; filter time constant=0.20 s. PI was the conservative lowest-grid corner under a development movement penalty, not a globally optimal tracking controller. The filter updates only on new valid acquisitions, resets when stale and adds lag.

Frozen outcomes - means over eight paired seeds


| Scenario | RMSE (um) PI / filter | Movement (mm/s) PI / filter |
|---|---:|---:|
| nominal | 20.66 / 20.85 | 91.50 / 29.81 |
| slow plant | 20.06 / 20.24 | 91.45 / 29.55 |
| fast diameter | 21.24 / 21.43 | 91.68 / 30.59 |
| combined sensing | 21.27 / 20.96 | 231.95 / 73.53 |
| deadband | 26.11 / 26.29 | 91.74 / 30.55 |
| over age | 24.13 / 24.13 | 0.00 / 0.00 |

Movement is total variation over 32 s, not energy. RMSE uses true simulated diameter; tolerance is assumed, not a product specification. All 96 runs completed numerically with zero observed constraint violations.

**All 96 failed regulation:** each spent more than 25% of the window outside +/-10 um. Mean outside fractions were about 59-68%. At over-age delay all 16 runs also failed the separate feedback-availability criterion: zero fresh observations.


---

<!-- Page 2 -->


What the study supports

A reproducible trade-off and an unmet assumed target - ready for questions, not deployment.

Three findings to explain

**1. Smoothness is not tracking accuracy.** In nominal, slow-plant, fast-diameter and dead-zone cases, filtering reduced mean movement by about 67-68% but increased true RMSE in every paired seed (mean +0.18 to +0.20 um).

**2. The combined case is mixed.** Mean filtered-minus-PI RMSE was -0.307 um: five seeds improved and three worsened. The observed range was [-2.349, +1.733] um. These ranges are not confidence intervals or physical uncertainty bounds.

**3. Filtering cannot restore fresh information.** With 0.6 s packet delay and a 0.4 s acquisition-age threshold, both policies held nominal command. Numerical integration success does not mean successful sensing or regulation.

Assumptions and verification

Equilibrium draw relation: d_eq=sqrt(4Q/(pi*v)). Assumed dynamics add speed and diameter lags. Evaluation includes selected lag changes and a hypothetical 2.5 mm/s actuator residual band; none is calibrated to FrED. Noise/losses are synthetic; temperature, tension, cooling, changing spool radius and timing jitter are omitted.

**73 host tests passed** and both prespecified half-step audits passed for one structural case/seed. Notebook 05 executed all eight code cells and five figures in a fresh in-process kernel. That verifies implementation, not physical behavior or general stability. Gustavo reports notebooks 00-04 passed on his Mac; 05 remains the local checkpoint.

Prior work and the next measurements

Selected Zhang (2024), Fillon (2025), Rosko (2024) and Sakib (2024) thesis methods establish prior diameter control/filtering and version-specific sensing concerns. Full reading-depth notes and canonical links are in docs/FOCUSED_METHODS_REVIEW.md. No device-code commit or novelty claim is established.

**1 | Version and target** - Which device/subsystem, actual quality tolerance and permissible operating envelope should this model represent?

**2 | Calibration** - How are diameter and achieved linear pulling speed measured, calibrated and assigned reference uncertainty?

**3 | Timing and missing data** - Are acquisition, processing, arrival and command timestamps logged, including jitter, invalid frames and loss reasons?

**4 | Dynamics and validation** - Are permitted run-level logs available for actuator/flow response, model fitting and an entire held-out validation regime?

A later redesign needs a separate development protocol and NEW held-out traces. Preserve this failed target and mixed findings. No researcher contact, physical experiment, public publication or optional estimator is initiated.
