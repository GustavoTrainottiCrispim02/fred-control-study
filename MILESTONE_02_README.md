# Milestone 02 — simulator verification

You reported notebook 01 worked on your Mac. Keep your existing project and .venv; no dependency was added. This update adds notebook 02, two-lag plant integration, command limiting, delayed/invalid measurement packets, freshness handling, replay traces and independent verification tests. The model remains assumed, not calibrated. PI tuning starts in notebook 03.

## Update the working project

Download the latest archive. In Downloads create a **new** folder `fred-milestone-02`, move the ZIP into it and double-click to extract. You should have `~/Downloads/fred-milestone-02/fred-control-study/APPLY_MILESTONE_02.py`. Run:

```bash
python3 "$HOME/Downloads/fred-milestone-02/fred-control-study/APPLY_MILESTONE_02.py" \
  --target "$HOME/Projects/fred-control-study"
```

This requires the supplied milestone-01 files as its baseline. It checks hashes of all changed existing files, refuses conflicts before writing, backs up changed originals, and preserves .venv, Git state, notebooks 00/01 (including executed outputs), local manifests and unlisted files. If it reports a conflict, keep your edits and share the listed paths; do not force-overwrite. A separately extracted copy can be previewed with `--check-only`.

Then:

```bash
cd "$HOME/Projects/fred-control-study"
source .venv/bin/activate
python -m pytest -q
```

The expected suite count is 34. In VS Code open `notebooks/02_simulator_and_verification.ipynb`, select the existing .venv kernel, restart and Run All. The updated code is available through the original editable installation; restarting avoids stale imports. The notebook should finish with:

```text
SIMULATOR CHECK PASSED — assumed-model implementation verified; no hardware validation.
```

## What to inspect

1. The analytic response check: numerical diameter follows an independent exponential solution.
2. Requested, limited and actual speed: command bounds, slew and actuator lag are separate effects.
3. Sensor event plots: invalid acquisition times, delayed arrivals, held fresh values and eventual staleness are distinct.
4. Numerical convergence: smaller aligned steps reduce discrepancy against an independent adaptive solution in the tested smooth case.
5. Deliberate zero-flow failure: logs and a reason/time remain available instead of silently clipping the model state.

Three new shared modules expose sensing, command-policy and event-loop behavior. The policies in this milestone are verification schedules and a hold adapter; they are not a tuned PI baseline. See docs/SIMULATOR_PROTOCOL.md, docs/DATA_DICTIONARY.md and reports/VERIFICATION_02.md for exact semantics and evidence.

The example outputs are explicitly simulated. Local notebook output goes under reports/verification/simulated_02_local/, separately from bundled Linux host evidence. A 0.20 s processing delay, 0.40 s freshness threshold, noise level and dropout burst are illustrative assumptions, not camera measurements. No physical safety, stable closed-loop operation or improved controller is established.

Next: explain acquisition versus arrival, command versus actual speed, and verification versus validation. Then build and fairly tune a PI baseline on development scenarios in notebook 03. Do not start frozen evaluation or optional learned estimators yet.
