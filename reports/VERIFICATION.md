# Milestone 0 verification evidence

Planning/access date: 2026-10-29. Exact execution timestamp, Python and platform are in `environment_linux.json`. These checks ran on the assistant's isolated **Linux** host, not Gustavo's Mac.

## Outcomes actually observed

| Check | Outcome | Evidence / limit |
|---|---|---|
| New environment | Created separate project `.venv` | Python 3.12.14, Linux x86_64; no prior project reused |
| Editable installation | Passed | `python -m pip install -e '.[dev]'` installed the src-layout package and requested scientific/dev tools |
| Dependency consistency | Passed | `python -m pip check`: no broken requirements found |
| Environment identity | Passed | `python -m fred_control.environment --snapshot-tag linux` verified the checkout's own venv prefix and recorded imported distribution versions |
| Notebook schema | Passed | nbformat validation before and after cell execution |
| Ordinary separate Jupyter kernel | **Blocked by host restrictions** | TCP and then local IPC launches both failed with `Operation not permitted`; no escalation attempted |
| Fresh in-process kernel | Passed | New Python process started a new ipykernel in-process kernel; all six code cells executed in order, zero cell errors, one plot captured; see `verification/execution_linux.json` |
| Independent numerical smoke check | Passed | Maximum absolute discrepancy from exp(-s): 1.877e-10, below the explicitly chosen 1e-7 check threshold; no relation to physical diameter accuracy |
| Plot | Rendered and visually inspected | `verification/environment_smoke_linux.png`: dimensionless axes, analytic/numerical legend, explicit environment-only title |
| Mac / VS Code frontend | **Not tested** | Gustavo must select `.venv/bin/python`, restart and run notebook 00 locally |
| Simulator tests, control experiments | **Not applicable yet** | No simulator/controllers/experiment results exist |

The executed reference notebook is `verification/00_environment_and_scope_inprocess_linux.ipynb`. The clean editable source is `../notebooks/00_environment_and_scope.ipynb`. In-process execution checks cell behavior and rich outputs in a fresh kernel, but does not exercise ordinary Jupyter transport or VS Code integration. Failed transport attempts remain documented rather than being counted as successful notebook launches.

## Reproduce the host-style cell check

From the activated project root:

```bash
python -m pip check
python -m fred_control.environment
python scripts/check_notebook_inprocess.py
```

The script starts a new in-process kernel and captures notebook outputs without OS socket transport. It writes small reference outputs under `reports/verification/`. On Linux it uses the `linux` tag; elsewhere `local`. This alternative does not replace the Mac's ordinary VS Code **Restart Kernel > Run All** checkpoint.

## Reproducibility record

`requirements-lock.txt` and `requirements-linux.txt` hold the same actually installed dependency snapshot, excluding this editable project. They are platform-specific tested resolutions, not universal or hash-verified locks. `environment_linux.json` contains observed direct package versions, Python/platform and timestamp. `STARTER_MANIFEST.json` identifies the delivered source/output bytes. No Git commit or remote is claimed.

No simulator verification, physical validation, statistical evaluation, controller stability proof or novelty assessment follows from these environment checks.
