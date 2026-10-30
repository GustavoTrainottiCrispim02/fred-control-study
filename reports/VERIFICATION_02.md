# Milestone 02 verification evidence — 2026-10-29

Gustavo reported milestone 01 worked on his Mac. The evidence below was produced on the assistant's Linux/Python 3.12.14 host, not on his Mac or a FrED device. No tuned controller comparison, frozen evaluation or physical validation is claimed.

## Completed checks

| Check | Observed outcome | Interpretation |
|---|---|---|
| Dependency consistency | pip check: no broken requirements | No new dependencies added |
| Combined physics/simulator suite | 34 passed | Independent equation/scaling/direction, timing, causality, constraints, missing data, replay, failure and convergence checks |
| Fresh notebook 00 | 6 code cells, 1 plot, 0 cell errors | New process/fresh in-process ipykernel |
| Fresh notebook 01 | 11 code cells, 3 plots, 0 cell errors | New process/fresh in-process ipykernel; clean notebook source preserved |
| Fresh notebook 02 | 9 code cells, 4 plots, 0 cell errors | New process/fresh in-process ipykernel |
| Visual review | Four notebook-02 figures inspected | Units/labels/legends legible; all explicitly simulated |
| Saved run records | JSON manifests parsed; logs/traces saved | Exact config, trace, policy, source hashes and failure statuses retained |

Ordinary Jupyter transport was blocked in the initial host milestone; these runs use in-process kernels, not a VS Code frontend or an ordinary socket kernel. Gustavo's next local checkpoint is notebook 02 with his existing .venv kernel. Exact cell execution records, source hashes and runtimes are under reports/verification/.

## Numerical results within the assumed model

- Equilibrium drift was 0 m in the stationary numerical check.
- Independent constant-speed exponential diameter solution: maximum absolute discrepancy was about 4.637e-15 m at dt=0.02 s. This is numerical agreement for an assumed equation, not measured diameter accuracy.
- The command-slew example's maximum limited-command increment was about 0.001 m/s, consistent with 0.05 m/s² times 0.02 s. Requested command, bounded/slew-limited command and actual speed are distinct.
- With 0.20 s processing delay and invalid frames acquired in [1.0,1.6) s, a scheduled 1.4 s request was held until fresh data returned at 1.8 s. The validity/freshness rule, not tuned diameter feedback, caused the deferral.
- Repeated timing runs with the same exogenous trace and fresh policy instances yielded identical state/packet logs and run-definition hashes.
- The intentional zero-flow failure at 1.0 s retained 51 state rows and a reason/time. It was not counted as a successful physical run or dropped from the notebook.

For a smooth constant-command case with slew explicitly disabled, RK4 diameter discrepancy against an independently written adaptive reference was:

| dt (s) | Maximum discrepancy (m) | Reduction on halving dt |
|---:|---:|---:|
| 0.100 | 4.040560759e-10 | — |
| 0.050 | 2.076891144e-11 | 19.45 |
| 0.025 | 1.182227385e-12 | 17.57 |

This supports numerical refinement for that smooth case. It does not establish convergence rates at discontinuities/active slew changes or physical model validity. The adaptive reference itself has finite numerical error.

## Reproduce

From the activated existing project root:

```bash
python -m pip check
python -m pytest -q
python scripts/check_notebooks_inprocess.py
```

For the normal local frontend, select the project's .venv kernel, restart and Run All in notebook 02. The expected final line is `SIMULATOR CHECK PASSED — assumed-model implementation verified; no hardware validation.` The notebook writes small simulated example records under reports/verification/simulated_02_local/ on macOS.

## Update/preservation checks

The milestone-02 helper is checked on temporary copies of the milestone-01 bundle, including locally modified executed-notebook markers and existing environment/Git markers. It checks all changed/new payload hashes before writing, refuses conflicts without changing files, backs up originals, preserves notebooks 00/01 and is idempotent. The executed update-check record is in reports/verification/update_check_02.json. These tests run on host copies, not on Gustavo's Mac.

## Limits

Physical scales, lags, timing, command limits and sensor noise/dropouts remain analyst assumptions. Temperature, tension, necking, cooling, changing radius, spatial transport and actual image formation are not resolved. The policies here are verification inputs/hold adapters, not a tuned PI/PID baseline. Metrics/windows, realistic tolerances, tuning effort and independent evaluation remain to be specified. Prior FrED diameter-control/filtering work is acknowledged; no originality claim follows from these checks.
