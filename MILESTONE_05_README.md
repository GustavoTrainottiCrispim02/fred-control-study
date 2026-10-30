# Milestone 05 — frozen robustness evaluation and core report

Gustavo reports notebook 04 passed locally. Continue the existing project/.venv; no core dependency was added. This update adds a frozen paired evaluation, hypothetical actuator residual dead zone, retained failure criteria, five figures, short report, two-page PDF/editable meeting brief, walkthrough and prioritized validation plan.

## Apply to the existing milestone-04 project

Download the updated archive, create a new `fred-milestone-05` folder in Downloads, move the ZIP there and double-click it to extract. Then:

```bash
python3 "$HOME/Downloads/fred-milestone-05/fred-control-study/APPLY_MILESTONE_05.py" \
  --target "$HOME/Projects/fred-control-study"
```

The helper verifies original milestone-04 hashes before changing listed files, stops for conflicts without writes, backs up changed originals and preserves notebooks 00–04, .venv, Git, local outputs/manifests and unlisted files. If it lists conflicts, keep your files and share the listed paths. `--check-only` previews changes. Do not replace the existing project with the extracted folder.

After success:

```bash
cd "$HOME/Projects/fred-control-study"
source .venv/bin/activate
python -m pytest -q
```

Expected: 73 checks. Open notebooks/05_frozen_robustness_evaluation.ipynb with the existing project kernel, restart and Run All. All eight code cells/five figures run in a fresh kernel; 96 primary runs plus two numerical audits took tens of seconds on the host, but Mac runtime may differ. Local output goes under reports/verification/simulated_05_local/, separate from bundled Linux evidence.

Do NOT run scripts/freeze_evaluation.py again: the supplied scientific snapshot was created before evaluation and the notebook verifies it. If that guard reports changed scientific files, stop and share the paths; do not overwrite the freeze. Editing notebook outputs does not alter the scientific snapshot.

Expected final line:

```text
ROBUSTNESS CHECK PASSED — frozen synthetic evaluation executed; regulation and feedback failures reported separately.
```

## What the result means

All 96 primary runs completed numerically with zero observed constraint violations, but ALL 96 failed the predeclared regulation criterion (>25% time outside assumed ±10 micrometers). The execution marker is not a claim of satisfactory regulation. Both controllers remain fixed: no retrospective tuning or threshold changes.

Filtering reduced mean command movement about 67–68% with usable feedback while increasing true RMSE slightly in four scenarios. Combined sensing had five improved/three worsened pairs, not a consistent benefit. Over-age measurements never provide fresh feedback; both policies hold nominal command. Eight-seed ranges describe synthetic variability, not confidence bounds or device uncertainty. Both predeclared dt audits passed for one seed/scenario.

Read reports/final_report.md, output/pdf/MEETING_BRIEF.pdf (two pages), MEETING_BRIEF.md, docs/FIVE_MINUTE_WALKTHROUGH.md and docs/VALIDATION_PLAN.md. These complete the core synthetic deliverables, with local reproduction still needed. Physical calibration/validation and novelty remain unestablished. Notebook 06 is optional and not started automatically. A later redesign needs separate development and NEW held-out evaluation traces; preserve these outcomes.
