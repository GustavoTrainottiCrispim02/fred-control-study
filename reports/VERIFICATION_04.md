# Notebook 04 verification and exploratory results — 2026-10-29

Gustavo reported notebook 03 passed on his Mac. Evidence below was produced on the assistant's Linux/Python 3.12.14 host, not on a FrED device or through direct access to his Mac. Numerical/physical parameters remain assumed. No independent robustness evaluation or filter optimization was performed.

## Verification evidence

| Check | Observed outcome | Limit |
|---|---|---|
| Compilation/dependencies | Source compiles; pip check reports no broken requirements | No new dependency |
| Combined suite | 62 passed | Includes hand EMA update, independent scipy.signal.lfilter reference, duplicate holding, acquisition gaps, future/reversed rejection, stale reset, metadata preservation, causal prefix, impulse/phase properties, tau=0 exact PI equivalence, callback and stress isolation |
| Notebooks 00–04 | Fresh process/in-process kernels; 6,11,9,8,8 code cells; zero cell errors | Does not exercise ordinary ZeroMQ transport or VS Code frontend |
| Notebook 04 figures | Five rendered and visually inspected | Sample/filter-only signals use post-step drawing to avoid implying response before acquisition |
| Development budget | 22 primary runs (11 pairs) plus 4 sensitivity runs = 26 unique runs | Only noise/combined cases have three stochastic repeats |
| Raw records | All 26 manifests and primary/sensitivity/paired tables retained and JSON parsed | All outputs explicitly simulated |

Actual execution hashes/timings are in reports/verification/. The first matrix run took about 4.3 s; the full notebook took about 23 s in its first host check. Runtime varies. Main tau=0.20 s and PI settings were declared before results and were not changed after inspection. Numerical outcomes were unchanged by the post-step visual QA correction.

## Fixed design and filter properties

PI remains normalized kp=0.5, ki=0.125/s, kaw=2/s, the movement-penalized lowest-grid choice from notebook 03. The main sample filter tau=0.20 s (not optimized here) updates only on a new valid acquisition; a held duplicate does not get iterated. Stale data clear memory and propagate invalid/None; first fresh recovery initializes directly from the arrived value. Raw newest-contribution timestamps/flags remain unchanged, while the filter still carries lag from older contributions. Previous limited-command feedback reaches the inner PI unchanged.

For fresh regular h=0.10 s, the main filter's low-frequency group delay is approximately 0.15415 s and its steady IID-white-input variance ratio approximately 0.24492. These are analytic sample-filter properties checked against independent phase/impulse calculations, not closed-loop tracking or camera precision. No filter delay is added again to packet-arrival times.

## Primary paired development results

All cases share an assumed 20 s horizon, [4,12) s +15% flow pulse and original initial state/model/constraints/gains. Tolerance remains an assumed +/-10 micrometers. RMSE uses true-state time weighting over [0,20); command movement is total variation of limited command in mm/s over the full run, not energy. Values below are means only where three noisy traces are present; deterministic conditions have one pair.

| Condition | Pairs | PI RMSE (µm) | Filtered RMSE (µm) | PI movement (mm/s) | Filtered movement (mm/s) |
|---|---:|---:|---:|---:|---:|
| clean | 1 | 14.805 | 14.950 | 5.023 | 4.987 |
| noise | 3 | 14.944 | 15.078 | 113.603 | 35.999 |
| delay | 1 | 14.992 | 15.143 | 5.068 | 5.033 |
| isolated_loss | 1 | 14.807 | 14.951 | 5.022 | 4.990 |
| burst_loss | 1 | 15.140 | 15.299 | 4.526 | 4.467 |
| combined | 3 | 15.822 | 15.630 | 103.563 | 32.811 |
| over_age | 1 | 19.882 | 19.882 | 0.000 | 0.000 |

The noise case's filtered-minus-PI RMSE difference averages +0.1341 µm, with observed range about [+0.1250,+0.1402] µm: slightly worse tracking with lower activity. Combined-case difference averages −0.1920 µm but ranges about [−0.8050,+0.3976] µm across three traces, so the improvement is not consistent in sign. No confidence intervals or independent-time-row tests are used. Ranges do not quantify physical model uncertainty.

All 26 runs completed without observed numerical failures or constraint violations. That does not establish successful regulation in every case. The no-fresh-control fractions are 0.010 clean/noise/isolated, 0.020 delay, 0.075 burst, 0.095 combined and 1.000 over-age. Startup is included. At 0.60 s latency every sample exceeds the 0.40 s freshness limit, so both policies lack feedback and filtering cannot help. Simulation status can be successful while the information task is unavailable.

At the 0.40 s delay boundary, a sample is usable exactly at aligned control ticks under the inclusive threshold; intermediate base-grid rows can be stale. This is an ideal-clock boundary behavior, not a jitter-robust hardware timing specification.

## Sensitivity and recovery

The predeclared clean/noise sensitivity uses tau=0/0.10/0.20/0.50 s at seed 4101 only. Stronger smoothing reduced noisy command movement but increased true RMSE in that example. Main tau stayed 0.20 s; no new winner was selected afterward.

Burst recovery verified stale policy interval [7.4,8.7) s, constant integral state while stale, filter reinitialization at 8.7 s with filtered value equal to the new raw value, and PI request equal to the preceding limited command on that tick. This is implementation evidence for the specified reset/alignment, not arbitrary-loss stability or physical state continuity.

## Reproduce and update safely

From the activated project root:

```bash
python -m pip check
python -m pytest -q
python scripts/check_notebooks_inprocess.py
```

For local VS Code restart and Run All in notebooks/04_noise_delay_and_dropouts.ipynb using the existing .venv kernel. Expected marker: `SENSING CHECK PASSED — causal-filter development trade-offs only; no independent evaluation.` Local simulated output tags differ from bundled host evidence.

The guarded updater is checked against temporary milestone-03 host copies, preserving locally modified notebooks 00–03 and environment/Git markers, checking payload hashes/original-byte backups, refusing conflicts before writes and allowing idempotent reapplication. Its executed record is reports/verification/update_check_04.json. These are host-copy checks, not direct Mac execution.

## Remaining limits

Only two scenarios contain three stochastic repeats, and all cases are exploratory under one nominal assumed plant. Actual camera/pixel formation, jitter, state-dependent failures, tension/cooling and changing radius are not resolved. No instability, generally superior filter, physical calibration, hardware safety or novelty is established. Notebook 05 must freeze independent scenario/settings/seed/failure definitions before robustness comparison and final reporting.
