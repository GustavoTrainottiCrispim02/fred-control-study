# Optional virtual-sensor extension — actual synthetic results

This appendix completes notebook 06 at Gustavo's explicit request after he reported notebooks 00–05 passed locally. It preserves notebook 05's frozen scientific files, original outputs/report/brief and unmet regulation target. No learned model, training, hyperparameter search, device calibration or new core dependency is introduced.

## Question and design

Does a causal nominal-model estimate improve on holding the latest raw measurement, and does an estimation benefit improve downstream PI control? General predict/correct context was read in J. C. Kantor's author-maintained state-estimation notes (https://jckantor.github.io/cbe30338-2021/04.02-State-Estimation.html), sections 4.2.3–4.2.7.2. The thermal example supplies general context only; our explicit nonlinear delayed-correction/replay/cap rules and constants are analyst choices. No source code, gains or validation transferred.

Both predictors accept only raw arrived fresh observations and preceding limited commands. The model assumes nominal Q0, v0/d0 and design lags; it receives no true flow, diameter, actual speed, future observation or evaluation-plant parameter. It corrects the stored acquisition-time diameter with fixed gain 0.5, then replays past commands to issue a current estimate. Earlier issued estimates/commands remain unchanged. Repeated acquisitions do not trigger extra corrections. Command reconstruction holds each preceding callback's endpoint command over that control interval, an approximation under base-grid slew ramps. Internal speed propagation is exact for the nominal first-order lag, with RK4 diameter stages at dt=0.02 s.

Both modes need a fresh anchor and have the same assumed maximum acquisition age 1.0 s. Raw freshness remains 0.4 s; prediction usability is a different logged flag and does not turn a stale measurement into a fresh one. Beyond the cap, output is unusable and PI uses its existing hold/freeze/recovery rule. At 0.6 s delay, no raw packet ever anchors either predictor; no model-only bootstrap is called valid sensing. Raw anchor timestamps are retained and telemetry distinguishes predictions from measurements.

## Pre-run protocol and separation

Read docs/VIRTUAL_SENSOR_PROTOCOL.md and configs/virtual_sensor.json for all definitions. Two 12 s nominal development probes (seeds 6101/6102; distinct +10% pulse) checked interfaces before the extension freeze; no setting was chosen from their results. No training split is claimed because no training occurs. Extension evaluation uses six new seeds 6301–6306 per four fixed regimes; no seed overlaps 03–05 or development 06. Six seeds characterize conditional synthetic variability, not physical uncertainty. Same seeds across scenarios intentionally provide common random numbers.

Frozen extension UTC 2026-10-30T04:13:53.684634+00:00, hash 4db7f3db98f79d56bca80e013dc3a2ff478e9adfd029b5e3639784bb1c12e290. It includes the original evaluation-freeze identifier, which in turn verifies the original scientific files. Both snapshots verify before evaluation and remain unchanged. The record is local, not external preregistration.

There are 24 fixed-command probe plant runs, each replayed through hold/model, and 72 downstream runs (raw PI/hold PI/model PI on the 24 shared traces). Total 96 evaluation executions, not 96 independent replications. Scenarios: nominal, burst, combined slow-lag/dead-zone mismatch with larger latency, and over-age delay. All new values are assumptions. The estimator always keeps nominal design parameters under mismatch. PI remains kp=0.5, ki=0.125/s, kaw=2/s, the conservative movement-penalized baseline, not a globally optimal control design.

## Metrics and results

Probe errors compare current estimate with current true diameter on common usable controller ticks in [2,24). Mean coverage accompanies conditional RMSE; incomplete/constraint-violating probes are ineligible, zero coverage means undefined RMSE. The masks match by construction and are checked. Six-run error means are not computed when a member is unavailable. Prediction-only tick counts/errors and all raw paired values are retained.

Downstream uses full [0,24) time-weighted tracking RMSE, ±10 micrometer tolerance, command total variation, and the same regulation criterion (>25% time outside tolerance), computational/constraint checks and separate raw-feedback criterion as 05. Raw PI has the original freshness policy; hold/model PI share the longer cap. Thus model-versus-hold isolates the added nominal model, while comparisons against raw PI also change the missing-data policy. Failure/unknown classifications are retained; poor regulation is never excluded from numeric pairs.

| Scenario | Mean common probe coverage | Hold probe RMSE (µm) | Model probe RMSE (µm) | Control RMSE difference mean [observed min,max] (µm) | Movement difference (mm/s over 24 s) |
|---|---:|---:|---:|---:|---:|
| nominal | 100.00% | 9.991 | 6.121 | 0.280 [-0.088, 0.371] | -85.087 |
| burst | 96.82% | 9.853 | 6.210 | 0.479 [-0.457, 1.129] | -78.831 |
| mismatch | 95.91% | 9.962 | 7.996 | -0.483 [-1.245, -0.035] | -82.556 |
| over_age | 0.00% | undefined | undefined | 0.000 [0.000, 0.000] | 0.000 |

Differences are MODEL minus HOLD; lower is smaller for each metric. Brackets are observed seed ranges, not confidence intervals. Model probe RMSE is lower in all six seeds of nominal, burst and mismatch. Yet model PI has a positive mean tracking difference in nominal/burst, with individual differences of both signs. Under the selected mismatch it reduces tracking RMSE in all six pairs; this does not establish a universal estimator/controller advantage. Mean movement falls substantially in usable-feedback cases. The over-age condition has undefined estimation error, zero coverage and identical held-command control.

All 96 plant evaluations complete numerically with zero observed constraint violations, but ALL 72 downstream control runs fail the unchanged regulation criterion. All 18 over-age policy runs also fail the raw-feedback availability criterion. Successful implementation and improved conditional estimation are not satisfactory regulation. Neither controller gains nor gain/cap/tolerance/scenario definitions were altered afterward. No instability is demonstrated or formally ruled out.

## Verification and saved evidence

86 host tests pass, including independent exponential/quadrature propagation references; cap/duplicate/timestamp/future-data protection; replay immune to truth-field changes; an unobserved-flow counterexample; zero-coverage/incomplete-probe handling; seed separation; and extension-freeze overwrite/mutation checks. Core scientific files and notebooks 00–05 match the supplied milestone-05 version. Fresh in-process notebook 06 execution uses eight code cells/five figures, not ordinary VS Code transport or Gustavo's Mac. Gustavo's local 06 run is still required.

The first notebook attempt executed/saved all evaluation records before a plotting cell hit an escaped-newline syntax error in its label. Corrected that presentation label, compiled all cells and reran successfully without altering scientific code/settings or either freeze. Final Markdown interpretation was added after outcomes; it does not affect computation. No unfavorable pair was discarded.

reports/verification/simulated_06_linux/ contains all run metrics/summaries, 96 manifests, full compressed plant/packet/controller logs, per-tick probe estimates and all 24 primary traces. Development rows are separate under simulated_06_development_linux/. New local Mac outputs use simulated_06_local/. Reruns reproduce the same frozen traces and do not add independent replicates.

## What remains unresolved

No flow/speed metrology, real image pipeline, time jitter, uncertainty-calibrated interval, physical validation, observability guarantee or current-device code/version inference. Unknown flow and structural mismatch can bias nominal-model extrapolation; a cap merely limits use, it does not quantify accuracy. The counterexample shows permitted information can be identical while true diameter differs. A learned residual would require a separate question, justified features, development/training runs and entirely held-out regimes, not random time-row splits or training on these evaluation outcomes. No learned extension is started automatically.

This layer adds an interpretable estimation/control trade-off; it does not erase the original study's failed target or demonstrate an industrial virtual quality sensor.
