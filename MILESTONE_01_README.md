# Milestone 01 — install and learn

Notebook 00 passed on your Mac according to your report. Continue using that existing project and .venv. This milestone adds equilibrium physics and a selected-section methods review; it adds no package dependencies and does not run a transient controller experiment.

## Apply to your existing Mac project

Download the updated archive to Downloads as `fred-control-study-starter.zip`. The following extracts it to a **separate new** staging folder, then checks/applies only listed updates to your existing project. It leaves .venv, Git state, notebook 00 and local outputs intact. Files that would be overwritten must match their original supplied versions; any conflict stops all writes, and changed original files are backed up before replacement.

```bash
python3 - <<'PY'
from pathlib import Path
from zipfile import ZipFile
import subprocess
import sys

archive = Path.home() / 'Downloads/fred-control-study-starter.zip'
staging = Path.home() / 'Downloads/fred-milestone-01'
target = Path.home() / 'Projects/fred-control-study'
if staging.exists():
    raise SystemExit(f'Staging folder already exists; inspect it before retrying: {staging}')
if not archive.is_file():
    raise SystemExit(f'Archive not found: {archive}')
with ZipFile(archive) as bundle:
    for name in bundle.namelist():
        parts = Path(name).parts
        if not parts or parts[0] != 'fred-control-study' or '..' in parts:
            raise SystemExit(f'Unexpected archive path: {name}')
    staging.mkdir()
    bundle.extractall(staging)
helper = staging / 'fred-control-study/APPLY_MILESTONE_01.py'
subprocess.run([sys.executable, str(helper), '--target', str(target)], check=True)
PY
```

If a conflict is reported, preserve both copies and share the listed paths. Do not force-overwrite the project. The updater will intentionally refuse user-edited context documents as well as edited source files. To preview a separately extracted update, invoke its helper with `--check-only`.

## Run the physics milestone

After the update succeeds:

```bash
cd "$HOME/Projects/fred-control-study"
source .venv/bin/activate
python -m pytest -q
```

The expected equilibrium suite count is 12. Open `notebooks/01_physics_and_operating_point.ipynb` in your existing VS Code window, select this .venv's kernel, restart and Run All. Editable installation means the added shared module is available without reinstalling the package. Restarting the kernel also avoids keeping old imports in memory.

Expected final message:

```text
PHYSICS CHECK PASSED — assumed equilibrium model only; no control experiment.
```

The notebook displays three figures: proposed feedback abstraction, equilibrium sweeps, and a local/nonlinear comparison. It derives Q0=9.817477042468104e-9 m³/s (about 0.58905 mL/min) from assumed diameter 0.50 mm and pulling speed 0.050 m/s. These are model calculations, not measured hardware findings.

## Read in this order

1. Notebook 01 alongside its Markdown, especially conservation and feedback sign.
2. docs/FOCUSED_METHODS_REVIEW.md for exactly what was read and what remains pending.
3. docs/ASSUMPTIONS_AND_PARAMETERS.md to distinguish assumptions from derived values.
4. docs/MATHEMATICAL_MODEL.md for the full local/dimensionless derivation.

## Checkpoint

Explain why doubling pulling speed gives d0/sqrt(2), why a too-thick observation should increase speed, and why tau_v/tau_d are unmeasured assumptions. Send any unclear concept or the first execution error. Next is notebook 02's simulator/timing verification; controller tuning remains later.

Backups are saved under reports/local_update_backups/. Review them before Git staging; they are local recovery copies, not scientific outputs. The update adds a .gitignore rule for that folder. No Git commit/remote action is performed by the helper.
