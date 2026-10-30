# Milestone 03 — PI baseline development

This adds notebook 03, normalized PI with command-tracking anti-windup, explicit missing/recovery state, controller-event logs, time-weighted metrics and a bounded development search. No new package dependency is needed. Use the existing project/.venv. The user requested proceeding to notebook 03; local execution of notebook 02 has not been independently inspected.

## Update the existing milestone-02 project

Download the updated archive. Create a new folder `fred-milestone-03` in Downloads, move the ZIP into it and double-click to extract. Then:

```bash
python3 "$HOME/Downloads/fred-milestone-03/fred-control-study/APPLY_MILESTONE_03.py" \
  --target "$HOME/Projects/fred-control-study"
```

The helper checks changed/new file hashes against the supplied milestone-02 baseline before writing. It backs up overwritten originals and preserves notebooks 00–02, the existing .venv, Git state, local manifests and unlisted files. If it reports a conflict, keep the files and share the listed paths. Do not force-overwrite. `--check-only` previews the update from a separately extracted copy.

After success:

```bash
cd "$HOME/Projects/fred-control-study"
source .venv/bin/activate
python -m pytest -q
```

Expected suite count: 49. In VS Code select the existing .venv kernel, restart and Run All in `notebooks/03_baseline_feedback_control.ipynb`. Its first code cell executes the declared 75-run search; allow it to finish. It took roughly 11–17 seconds for the search/notebook on the host; Mac runtime may differ. Fresh kernels also avoid stale imported modules after the editable code update.

Expected final line:

```text
BASELINE CHECK PASSED — PI development comparison only; no independent evaluation.
```

## What the notebook establishes

The fixed development objective selected normalized kp=0.5 and ki=0.125/s, at the lowest searched corner. Stronger tested gains tracked more closely but caused more command movement. This is a bounded, movement-penalized choice, not a global or tracking-only optimum. All 25 pairs/75 run rows are retained. The same three traces were used for tuning and comparison, so results are resubstitution, not independent validation.

The infeasible-flow diagnostic did not activate saturation under the selected gains; that null result stays visible. Anti-windup's recurrence is separately checked with a hand-calculated discrepancy. The missing-data diagnostic freezes integration, holds the preceding limited command and aligns integral state on recovery for command continuity.

Read the equations, assumptions and comprehension questions rather than only running cells. `docs/BASELINE_PI_PROTOCOL.md` documents the predeclared design, objective, tuning budget and comparison limits. `configs/baseline_pi.json` records selected settings. Raw metrics and complete selected-run logs are explicitly simulated; local outputs go under reports/verification/simulated_03_local/.

Next is notebook 04's separate sensing stresses and one causal low-pass improvement. Independent model-robustness evaluation stays in notebook 05. Device calibration, hardware safety/stability and novelty remain unestablished.
