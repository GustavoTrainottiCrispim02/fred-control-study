# Notebook 04: sensing stresses and one causal low-pass improvement

Declared before running these comparisons, 2026-10-29. This is exploratory development. The recorded notebook-03 PI (kp=0.5, ki=0.125/s, kaw=2/s) is held fixed. It is a conservative boundary winner under its declared movement penalty, not a globally/tracking-optimal controller. No PI retuning, additional advanced controller or evaluation run is performed here.

## Filter definition and timing

For each newly available valid acquisition j, update z_j = a_j z_(j-1) + (1-a_j)y_j, with a_j=exp(-Delta_acquisition_time/tau_f). A current arrived observation is used only at its current controller call; no future packet, interpolation using future values or retrospective change to earlier outputs is allowed. The exponential pole defines this discrete smoothing rule; it is not a claim of exact continuous camera dynamics during missing intervals.

Initialize with the first fresh observation itself, without nominal/true diameter. Do not update repeatedly on the same held acquisition. Invalid/stale observations clear filter memory and are forwarded invalid with None, so the existing PI freezes I/holds command. The first fresh observation after a stale interval reinitializes z=y and the PI aligns its integral for command continuity. Skipped invalid packets that leave the previous observation still fresh do not cause artificial resets; the next valid acquisition uses its actual elapsed acquisition interval.

Preserve acquisition/arrival timestamps, validity, age and new-data flags. These timestamps identify the newest contributing measurement, not the effective age of the smoothed history. Filter memory adds phase lag; it must not be hidden by re-stamping data or counted as an extra packet-processing delay. Forward the preceding limited-command callback to the same inner PI. No true state/flow/actual actuator speed is exposed.

Choose tau_f=0.20 s before inspecting results: two 0.10 s sensor periods and 0.10 of the assumed diameter lag. It is an analyst design choice, not a tuned/calibrated constant. For regularly spaced fresh samples with period h, the discrete transfer function is (1-a)/(1-a z^-1). Its low-frequency group delay is h*a/(1-a); its steady white-input noise variance ratio is (1-a)/(1+a). These describe the linear sample filter under fixed-rate/IID assumptions, not closed-loop tracking or real-camera uncertainty. Tau=0 is a bypass used for implementation checks.

## Bounded stress matrix

Use the same assumed nominal plant, positive command bounds, slew, 20 s duration, 0.02 s integration, 0.10 s control/sensor periods, reference/initial state and [4,12) s +15% flow pulse across all cases. The PI sees observations and prior limited commands only. Freshness threshold remains 0.40 s since acquisition. Additive noise is in diameter, not pixel space; bias is zero and missing frames are scripted, not inferred from a device.

| Scenario | Noise std / d0 | Processing delay (s) | Invalid acquisition times | Seed IDs |
|---|---:|---:|---|---|
| clean | 0 | 0.20 | none | 4101 |
| noise | 0.02 | 0.20 | none | 4101,4102,4103 |
| delay | 0 | 0.40 | none | 4101 |
| isolated_loss | 0 | 0.20 | individual frames at 6,10,14 s | 4101 |
| burst_loss | 0 | 0.20 | [7,8.5) s | 4101 |
| combined | 0.02 | 0.40 | [7,8.5) s | 4101,4102,4103 |
| over_age | 0 | 0.60 | none | 4101 |

This gives 11 pre-generated exogenous traces and 22 primary runs: unfiltered PI and the fixed-tau filtered PI for each trace. Only noisy/combined cases have three stochastic repeats; deterministic cases are run once, not counted as independent stochastic replications. Reuse named stream definitions and the exact trace for each controller pair. Shared exogenous noise does not mean forcing the same measured diameter onto different closed-loop plant trajectories.

All times are grid aligned. At delay=0.40 s and threshold=0.40 s, a regularly arriving sample can be usable exactly at a control tick, even if the held observation is stale between such ticks. At delay=0.60 s every arrived sample exceeds the threshold; both policies should lack fresh feedback. This is an information-outage boundary check, not automatically a numerical/physical run failure.

## Prespecified sensitivity, not parameter selection

For clean and noise scenarios at seed 4101 only, show tau_f in [0,0.10,0.20,0.50] s. Reuse primary-run bypass/0.20 s results and add only four runs for 0.10/0.50 s. Total closed-loop budget is 26 runs. Keep 0.20 s as the main design regardless of which sensitivity point looks best. Do not select examples, change PI gains or expand the matrix after inspecting outcomes.

## Metrics and interpretation

Use notebook-03 true-state time-weighted RMSE, fraction outside the same assumed +/-10 micrometer tolerance, limited-command total variation, run duration, failure/constraint counts and [0,20) s window. Add fraction of actual controller calls without a fresh observation; it measures information availability, not physical failure probability. Use filtered-minus-unfiltered paired raw differences per scenario/seed. Summaries report mean and min/max across the three noisy traces where present; deterministic cases have one pair. Ranges are not confidence intervals and do not represent model uncertainty.

Retain failed/incomplete runs with missing tracking scores and explicit counts; do not create a success-only mean when any paired run fails. A filter may reduce activity while worsening tracking due to added lag. Zero differences or no improvement are legitimate outcomes. No instability, real-device camera behavior, measured scrap/energy, broad superiority or novelty claim follows from this bounded development matrix.

## Verification and sources

Verify hand-computed filter steps, agreement with an independently configured scipy.signal.lfilter on fixed-rate deviations, duplicate-frame holding, real acquisition intervals, future/out-of-order rejection, timestamp/age preservation, stale reset/reinitialization, tau=0 equivalence to baseline, command-feedback forwarding and causal output prefixes. The official SciPy lfilter documentation is the reference for the independent difference-equation check; the project uses its own explicitly defined scalar EMA. No new dependency is added.

Next milestone: freeze the final protocol/controller/filter settings, failure definitions, scenarios and independent seeds before notebook 05. No evaluation trace is consumed here.
