# Milestone 04 — sensing stress and a causal filter

Gustavo reported notebook 03 passed on his Mac. Continue the existing project/.venv; no dependency was added. This update adds notebook 04, one causal sample low-pass filter, a wrapper forwarding the same PI command feedback, paired sensing stresses, a small fixed-parameter sensitivity and explicit stale/reset checks.

## Apply to the existing milestone-03 project

Download the latest archive. Create a new `fred-milestone-04` folder in Downloads, move the ZIP there and double-click to extract. Then:

```bash
python3 "$HOME/Downloads/fred-milestone-04/fred-control-study/APPLY_MILESTONE_04.py" \
  --target "$HOME/Projects/fred-control-study"
```

The helper checks the supplied milestone-03 file hashes before changing anything, refuses conflicting edits, backs up changed originals, and preserves notebooks 00–03, .venv, Git state, local outputs/manifests and unlisted files. If it reports a conflict, keep the files and share its listed paths. `--check-only` previews the update from the separately extracted copy.

After success:

```bash
cd "$HOME/Projects/fred-control-study"
source .venv/bin/activate
python -m pytest -q
```

Expected suite count: 62. Select the existing project kernel in VS Code, restart and Run All in `notebooks/04_noise_delay_and_dropouts.ipynb`. It runs 22 primary controller runs (11 paired comparisons) plus four extra sensitivity runs and saves all metrics/manifests before plotting. Host runtime was several seconds for the matrix and about 20–25 s for the full notebook; Mac runtime may differ.

Expected final line:

```text
SENSING CHECK PASSED — causal-filter development trade-offs only; no independent evaluation.
```

## Read the trade-off, not just the smooth signal

The PI gains remain kp=0.5, ki=0.125/s and kaw=2/s. The main filter tau=0.20 s was chosen before the comparisons, not optimized after inspecting them. It updates once per new valid acquisition, preserves raw acquisition/arrival/age metadata, clears stale history and initializes from the first recovered observation. It adds phase lag even though packet timestamps are unchanged.

Filtering reduced noisy-case command movement substantially while slightly worsening true-diameter RMSE in several conditions. Combined stresses had a small mean RMSE improvement, but its three paired differences span both signs. When delay exceeded the freshness threshold, both controllers lacked fresh feedback and filtering provided no benefit. This is exploratory assumed-model evidence, not real camera calibration or general controller superiority.

Read docs/SENSING_STRESS_PROTOCOL.md and reports/VERIFICATION_04.md for the fixed matrix, actual numbers and limitations. Only noisy/combined cases have three stochastic repeats; observed ranges are not confidence intervals. The five figures cover causal step response, paired differences, noisy signals/commands, tau sensitivity and burst recovery.

Local output is explicitly simulated under reports/verification/simulated_04_local/, separate from bundled Linux evidence. Next is notebook 05: freeze settings/protocol/failure definitions and independent scenarios/seeds before robustness evaluation. No independent evaluation runs or optional estimator are performed in this update.
