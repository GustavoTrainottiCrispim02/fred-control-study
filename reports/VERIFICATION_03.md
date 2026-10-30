# Notebook 03 verification and development results — 2026-10-29

This evidence was produced on the assistant's Linux/Python 3.12.14 host. The user asked to proceed to notebook 03; direct local notebook-02/03 execution has not been inspected. All results below are simulated from assumed dynamics, not measured FrED performance.

## Implementation verification

| Check | Observed result | Limit |
|---|---|---|
| Compilation and dependency consistency | Source compiles; pip check has no broken requirements | No new dependency added |
| Combined physics/simulator/PI/metric suite | 49 passed | Includes independent hand-calculated PI/anti-windup updates, sign, clock, dropout freeze/recovery, preceding-command feedback, feasible equilibrium and irregular-interval metrics |
| Notebooks 00–03 | Fresh process/in-process kernels; 6, 11, 9 and 8 code cells respectively; zero cell errors | Does not exercise VS Code frontend or ordinary ZeroMQ transport |
| Notebook 03 figures | Four rendered/visually inspected | Gain objective, paired response, infeasible demand and dropout state diagnostics |
| Development search | 25 pairs × 3 traces = 75 runs | Predeclared grid/objective unchanged; same three traces reused for selection/display |

Exact executed notebook records, code/config/trace/protocol hashes, tables and timings are saved under reports/verification/. The search took about 11 s in the first host run and the complete notebook about 17 s in its initial full check; runtime varies. The first orchestration import exposed a parenthesis error before search execution; it was corrected and compilation/fresh notebook execution passed. This did not change the protocol or inspected gain budget.

## Selection and paired development metrics

The fixed objective selected normalized kp=0.5 and ki=0.125/s, kaw=2/s. Dimensional equivalents at v0/d0=100/s are Kp=50/s and Ki=12.5/s². The winner lies on the lowest searched corner. It is not globally optimal or best for tracking alone. Stronger tested settings reduce tracking error with higher activity. No automatic grid expansion or objective change was made after observing this result.

All metrics below use true-state left-held intervals over [0,20) s. Tolerance is an assumed ±10 micrometers (2% of d0). Movement is total variation of limited command in mm/s over the full 20 s, not an energy measure.

| Development scenario | Policy | True RMSE (µm) | Fraction outside assumed tolerance | Command movement (mm/s) |
|---|---|---:|---:|---:|
| nominal | Constant command | 0.000 | 0.000 | 0.000 |
| nominal | PI | 0.000 | 0.000 | 0.000 |
| flow pulse | Constant command | 19.882 | 0.494 | 0.000 |
| flow pulse | PI | 14.861 | 0.408 | 11.917 |
| flow reversal | Constant command | 14.142 | 0.550 | 0.000 |
| flow reversal | PI | 13.054 | 0.537 | 11.099 |

PI-minus-constant RMSE differences are approximately −5.021 µm and −1.088 µm on the disturbed development cases. The two nominal errors are zero, so nominal percentage improvement is undefined. No simulated failures or constraint violations occurred in the 75 tuning or six final paired runs. That is a result within these assumed cases, not an estimate of real failure probability. Every candidate/run row is retained; failed/incomplete cases would be ineligible rather than averaged away.

The mean selected objective is approximately 0.02167835, combining normalized RMSE and an analyst movement weight of 0.02. This chosen design preference should be reconsidered only as an explicit later development decision if the real application demands a different trade-off. Reusing selection traces makes these resubstitution results; there is no independent generalization interval or time-row significance test.

## Post-selection diagnostics and retained null result

- Infeasible flow: tripling flow on [4,12) s would require 0.15 m/s at d0, above the assumed 0.10 m/s bound. With selected slow gains the limited command peaks near 0.08041 m/s and saturation fraction stays zero. The diagnostic therefore does not demonstrate saturation recovery or anti-windup performance. Large tracking error and the null saturation result remain in the notebook. The unit suite separately verifies a forced command-discrepancy back-calculation exactly.
- Dropout: invalid frames acquired on [7,8.5) s create a stale controller interval [7.4,8.7) s. Integral contribution is constant throughout it; on the 8.7 s recovery tick the request equals the preceding limited command. This verifies the specified command-alignment rule, not physical closed-loop stability under arbitrary losses.

## Reproduce

From the existing activated project:

```bash
python -m pip check
python -m pytest -q
python scripts/check_notebooks_inprocess.py
```

For local VS Code, restart and Run All in notebooks/03_baseline_feedback_control.ipynb with the existing .venv kernel. Its first code cell reruns the fixed search. Expected final marker: `BASELINE CHECK PASSED — PI development comparison only; no independent evaluation.` Local output tags differ from bundled host evidence.

The guarded milestone-03 helper is checked against temporary host copies of the milestone-02 archive: completed notebooks/environment/Git markers preserved, payload hashes correct, original-byte backups, conflict rejection before writes and idempotence. Its executed record is reports/verification/update_check_03.json.

## Remaining limitations

The assumed plant, time constants, sampling/latency/noise, constraints and tolerance are not physically calibrated. Design and development use the same nominal assumed plant. Prior FrED diameter PID/filtering is acknowledged. No derivative/filter improvement, independent robustness evaluation, novelty claim or safe/stable hardware operation is established here.
