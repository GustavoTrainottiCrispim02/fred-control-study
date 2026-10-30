# Reliable fiber-diameter control under sensor noise and delay

## Scope and main finding

This reduced-order laptop study, inspired by FrED, compares an existing normalized PI baseline with the same PI plus a causal measurement low-pass filter. All data are synthetic. In the frozen evaluation, filtering reduced command movement substantially while slightly worsening true-diameter tracking in four usable-feedback scenarios. Combined sensing stress had mixed run-level tracking effects. When all packets were too old, neither policy received feedback and the filter had no effect.

**Neither controller met the predeclared regulation target: all 96 primary runs spent more than 25% of the 32 s window outside the assumed ±10 micrometer tolerance.** All 96 nevertheless integrated to completion without observed constraint violations. This is a failure of the fixed designs against an assumed criterion, not a numerical failure or a hardware failure probability. No gains, filter settings or thresholds were changed after this result.

## Prior work and evidence boundary

Selected full-text methods reviewed earlier establish that FrED diameter feedback and smoothing already exist. Zhang (2024), selected pp. 37–40 and 45–53, describes conservation, camera calibration, diameter PID/filtering and tracking. Fillon (2025), selected Chapter 2 pages, distinguishes frame throughput from valid detections and examines sensing under stationary/moving conditions. Rosko (2024), pp. 55–64, records actuation/sensing limitations in a historical build. Sakib (2024), selected PDF pp. 63–71 and 80–81, describes a distinct PLC variant with nested loops. These support motivation and prior overlap, not our parameter values, noise law or present-device performance.

Ponce et al. (2025) was accessible only through official summary/metadata, not full methods. A 2026 preprint was abstract/metadata-only. No public device-code commit has been inspected. This milestone does not add a literature search or novelty assessment. The full reading-depth/access ledger is [FOCUSED_METHODS_REVIEW.md](../docs/FOCUSED_METHODS_REVIEW.md) and references/source_access_01.json. Canonical sources:

- Zhang: https://hdl.handle.net/1721.1/157159
- Fillon: https://hdl.handle.net/1721.1/163452
- Rosko: https://hdl.handle.net/1721.1/157212
- Sakib: https://hdl.handle.net/1721.1/155900
- Ponce et al.: https://doi.org/10.1109/SoutheastCon56624.2025.10971642 (summary-only review)

## Mathematical and implementation model

Equal density, circular section and negligible equilibrium accumulation give Q=pi*d²*v/4 and d_eq=sqrt(4Q/(pi*v)). We assume dv/dt=(u-v)/tau_v and dd/dt=(d_eq-d)/tau_d; the equilibrium mass-conservation map does not establish this dynamic law. Nominal d0=0.5 mm, v0=50 mm/s and derived Q0=9.817477e-9 m³/s (0.58905 mL/min). Both lags (0.25 s speed, 2 s diameter), positive speed bounds [25,100] mm/s, command slew 50 mm/s², sensing statistics and tolerance are analyst assumptions. None is physically calibrated. See [parameter ledger](../docs/ASSUMPTIONS_AND_PARAMETERS.md).

The normalized error is (available observation-reference)/d0; positive gain magnitudes increase speed when the fiber appears thick. PI kp=0.5, ki=0.125/s, kaw=2/s is inherited from the bounded development grid in 03. It was the lowest grid corner under a predeclared tracking-plus-movement penalty; stronger tested gains tracked better with more movement. It is not globally optimal or a tracking-only optimum. Our evaluation does not hide this baseline limitation or retune it.

The filter z_j=exp(-Delta_t_acq/0.2)*z_previous+[1-exp(-Delta_t_acq/0.2)]*y_j updates once per new valid acquisition. At uniform 0.1 s spacing its low-frequency group delay is about 0.154 s; packet latency is separate. Duplicate held acquisitions do not get extra smoothing. Stale data clear filter history; fresh recovery initializes directly. PI holds the prior limited command and freezes I while stale, then aligns I on recovery. The wrapper forwards causal command feedback unchanged. Neither policy receives true speed/diameter/flow or future measurements. Preserved packet timestamps identify the newest contribution, not the age of all filter memory.

The hypothetical structural case uses dv/dt=sign(u-v)*max(abs(u-v)-delta,0)/tau_v, delta=2.5 mm/s (5% v0). This continuous residual band is not measured FrED deadband, hysteresis or backlash. Independent exponential references verify the implemented law outside the band; in-band hold is tested. Zero width recovers the design law.

## Development versus frozen evaluation

Notebook 03 tunes only three development traces under a declared 25-pair gain grid; notebook 04 fixes PI/main tau and explores 26 sensing/sensitivity runs. Neither is held-out evaluation. Their original outcomes and null diagnostics remain in VERIFICATION_03.md and VERIFICATION_04.md.

Before evaluation, scientific source/config/protocol hashes were frozen at 2026-10-30T03:50:40.016120+00:00 in configs/evaluation_freeze.json. All evaluation run timestamps occur afterward. This is a local pre-run record, not external preregistration or a tamper-proof audit. Every notebook run verifies the snapshot, and settings were not changed after outcomes. [Protocol](../docs/EXPERIMENT_PROTOCOL.md) and configs/evaluation.json define the complete matrix.

Six scenarios, eight new independent seeds 51001–51008, two fixed policies: 48 paired traces, 96 primary runs. Nominal, slow lags (0.5,3) s, fast diameter lag 1 s, combined sensing (3% d0 noise, 0.4 s delay, 5% frame loss plus [10,11.5) s burst), hypothetical dead zone and over-age delay 0.6 s. Other scenarios use 1% d0 noise and 0.2 s latency. Staleness is 0.4 s acquisition age. At delay=0.4 s, freshness at controller ticks depends on ideal clock alignment; jitter is omitted.

All runs last 32 s with fixed reference, initial equilibrium, dt=0.02 s and sample/control=0.1 s. Flow is +18% on [4,13), -12% on [17,25), otherwise nominal, multiplied by 1% Gaussian jitter held in 0.5 s blocks. Named PCG64 noise/dropout/flow streams are generated before each pair and reused. Seeds do not overlap development. Reusing each seed across scenarios introduces intentional common random numbers; scenarios are not independent draws from a physical population.

## Metrics, failures and analysis

Time-weight left-endpoint true errors over [0,32): RMSE; fraction outside assumed ±10 micrometers; total variation of limited command including the initial transition from v0. Terminal rows close coverage without extra control. Report separate computational failure (failed/incomplete horizon), active violating-row count (positive finite states/flow, actual/limited speed bounds or command slew), regulation criterion (>25% time outside tolerance), and feedback criterion (>20% control ticks without fresh data including startup). Regulation is unknown after computational failure/constraint violation, not passed. Saturation alone is not a violation. Movement is not energy; outside-tolerance time is not measured scrap.

All run-level pairs are retained, including poor regulation. If either member is computationally incomplete or violates constraints, its difference is null and the all-eight scenario numeric aggregate is null. No success-only mean, penalty imputation, combined metric winner, pooled scenario score or time-row test is used. Report mean, sample SD, observed min/max and sign counts over seeds; ranges are not confidence intervals. Eight simulation repeats characterize synthetic randomness conditional on chosen models, not physical uncertainty.

## Actual frozen results

All 48 pairs are numerically eligible; all 96 primary runs completed with zero observed constraint-violating rows. Values below are per-policy means over eight seeds. Differences are FILTERED minus PI; negative RMSE difference favors filtering. Brackets are observed paired min/max, not CI.

| Scenario | PI RMSE (µm) | Filter RMSE (µm) | Difference mean [range] (µm) | Command movement PI / filter (mm/s over 32 s) | Outside tolerance PI / filter (%) |
|---|---:|---:|---:|---:|---:|
| nominal | 20.661 | 20.853 | +0.192 [+0.183, +0.201] | 91.50 / 29.81 | 58.93 / 58.96 |
| slow_plant | 20.057 | 20.243 | +0.186 [+0.178, +0.197] | 91.45 / 29.55 | 61.89 / 61.98 |
| fast_diameter | 21.239 | 21.434 | +0.196 [+0.187, +0.202] | 91.68 / 30.59 | 60.82 / 61.56 |
| combined_sensing | 21.272 | 20.965 | -0.307 [-2.349, +1.733] | 231.95 / 73.53 | 67.82 / 63.02 |
| deadband | 26.110 | 26.289 | +0.179 [+0.134, +0.206] | 91.74 / 30.55 | 66.77 / 67.86 |
| over_age | 24.126 | 24.126 | +0.000 [+0.000, +0.000] | 0.00 / 0.00 | 64.32 / 64.32 |

In nominal, slow-plant, fast-diameter and dead-zone cases, all eight RMSE differences are positive: a roughly 0.18–0.20 micrometer mean tracking penalty. Mean command movement drops about 67–68%. The lowest RMSE for a slower plant under this finite-window input does not establish universal robustness; transients/duration differ by assumed dynamics.

Combined sensing has five negative and three positive tracking differences; mean -0.307 micrometers spans [-2.349,+1.733] micrometers. Mean outside fraction falls from 67.82% to 63.02%, yet all runs of both policies still fail the frozen regulation criterion. Lower mean RMSE alone does not establish consistent superiority.

Every primary run in every scenario exceeds the >25% outside criterion (8/8 per policy per scenario), with mean outside fractions about 59–68%. The fixed movement-penalized baseline and its filter wrapper do not achieve the assumed tolerance target for these disturbances. This finding is retained rather than followed by retrospective tuning.

At over-age delay all 16 runs have zero fresh control observations; both policies hold nominal command, have zero movement and identical true trajectories. These 16 fail the availability criterion. Other scenarios do not cross that >20% availability threshold (nominal-like mean 0.625% unavailable; combined 10.703%). That threshold is not a guarantee of adequate sensing. No instability was demonstrated or formally ruled out.

## Numerical verification and reproducibility

73 host tests pass, including earlier analytic/timing/causality/limit/PI/filter checks and new dead-zone analytic, trace refinement/replay, freeze-guard, failed-pair and partial-log tests. A first dead-zone exponential test at dt=0.01 s missed its strict 5e-11 m/s bound by about 0.35e-12; its independent-reference test was refined to dt=0.005 s before freezing/running evaluation, without changing the primary evaluation or audit tolerances. This is numerical test refinement, not outcome-based controller tuning.

The two prespecified half-dt audit runs both pass. PI/filtered RMSE discrepancies are about 0.00530/0.0000931 micrometers, outside-fraction discrepancies 0.000625/0.0003125, movement discrepancies 0.000324/0.00000000620 mm/s. Thresholds were 0.1 micrometers, 0.01 and 1 mm/s respectively. This checks one scenario/seed, not every discretization or omitted physical effect.

Host execution uses fresh in-process ipykernels in separate Python processes because ordinary socket Jupyter transport was unavailable in earlier checks. It verifies code/rich outputs, not VS Code transport or Gustavo's Mac. Gustavo reports 00–04 passed locally; 05 is the next local checkpoint. No new project dependency was required.

Reproduce on the updated editable project: activate .venv, run `python -m pytest -q`, restart the project kernel and Run All in notebooks/05_frozen_robustness_evaluation.ipynb. Do not recreate the supplied freeze. The evaluation runs about tens of seconds on the host; Mac runtime may differ. All 98 manifests and full compressed state/packet/controller logs, 48 primary replay traces, raw metrics/paired summaries and audit table are under reports/verification/simulated_05_linux/. Local notebook outputs go to simulated_05_local/. Reruns reproduce frozen cases; they are not extra independent evidence.

## Selected figures

The figures are explicitly assumed-model/simulated outputs; all seeds shown as response examples were fixed before results.

![Assumed draw relationship and hypothetical actuator law](verification/05_frozen_robustness_evaluation_figure_1_linux.png)

![All paired RMSE and command-movement differences, observed ranges](verification/05_frozen_robustness_evaluation_figure_2_linux.png)

![Regulation and feedback criteria, separate from numerical completion](verification/05_frozen_robustness_evaluation_figure_3_linux.png)

![Nominal and combined responses at prespecified seed 51001](verification/05_frozen_robustness_evaluation_figure_4_linux.png)

![Hypothetical dead-zone response at prespecified seed 51001](verification/05_frozen_robustness_evaluation_figure_5_linux.png)

The exploratory sensing/raw-filter and burst-recovery figures remain in notebook 04; baseline comparison is in notebook 03. For the closed-loop topology and acquisition/arrival sequence read MATHEMATICAL_MODEL.md and SIMULATOR_PROTOCOL.md.

## Limitations and next decision

See [LIMITATIONS.md](../docs/LIMITATIONS.md) and [VALIDATION_PLAN.md](../docs/VALIDATION_PLAN.md). No real measurements, device calibration, current hardware/code inspection, validated noise/dropout/bias law, jitter, tension/cooling/spool-radius effects, safety analysis, general stability result or novelty claim. Parameter corners/one dead zone are not a probability distribution over physical uncertainty. A smooth filter is not a virtual quality sensor; no learned model was trained.

The completed core study provides a transparent trade-off and an unmet assumed target. A future redesign would need an explicitly separate development protocol, potentially revisiting the movement penalty/operating envelope, followed by NEW held-out evaluation; reusing these seeds for tuning would consume this evaluation set. First prioritize meaningful tolerances, timing/calibration and actuator/flow measurements if permission/device access becomes available. No contact, public publication or optional notebook 06 is initiated automatically.
