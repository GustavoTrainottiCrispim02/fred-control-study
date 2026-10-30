# Milestone 06 — bounded causal virtual sensing and GitHub preparation

Gustavo reports 00–05 passed locally and requests optional 06 plus a GitHub repository/commit. Continue the existing project/.venv; no core dependency was added. Original 05 scientific code/config/freeze, outputs, report and brief remain intact. This layer does not retune the PI or repair its failed regulation target retrospectively.

## Apply to the existing milestone-05 project

Create a NEW `fred-milestone-06` folder in Downloads, move the downloaded ZIP there and double-click to extract. The download contains the project and a separate git-transfer folder. From Terminal:

```bash
python3 "$HOME/Downloads/fred-milestone-06/fred-control-study/APPLY_MILESTONE_06.py" \
  --target "$HOME/Projects/fred-control-study"
```

The updater verifies original hashes, refuses conflicts without changes, backs up changed originals and preserves notebooks 00–05, .venv, Git state, local manifests/outputs and unlisted files. It does not import the host's Git history into your working project. If it lists conflicts, keep your files and share the listed paths. `--check-only` previews changes. Do not replace the existing project folder with the extraction.

After success:

```bash
cd "$HOME/Projects/fred-control-study"
source .venv/bin/activate
python -m pytest -q
```

Expected: 86 checks. Open notebooks/06_virtual_sensor_optional.ipynb with the existing project kernel, restart and Run All. Expected eight code cells/five figures; host runtime was tens of seconds, Mac runtime may differ. Local records go to reports/verification/simulated_06_local/, separate from bundled host results. Do not recreate/overwrite either supplied scientific freeze. If a guard reports modified scientific paths, stop and share them.

Expected final line:

```text
VIRTUAL SENSOR CHECK PASSED — causal fixed-design extension; coverage, control failures and model limits retained.
```

## Findings and GitHub next action

Model probe RMSE is lower at common coverage in nominal/burst/mismatch. Downstream model PI has slightly worse mean tracking in nominal/burst and better in this selected mismatch, while lowering movement. All 72 new control runs still fail the unchanged assumed regulation criterion. Over-age has zero estimator coverage/error undefined, not perfect estimates. These are conditional synthetic findings, not physical validation or general superiority. Read reports/VIRTUAL_SENSOR_REPORT.md.

Review GITHUB_PUBLISH.md to commit/publish PRIVATE fred-control-study under verified login GustavoTrainottiCrispim02. The available GitHub connector has no repository-creation action and host gh is unavailable, so no remote creation/push is claimed. A local host checkpoint/portable bundle is included as an optional separate snapshot; publish your working Mac project to preserve its own edits/history. No license/public visibility/Pages is selected.
