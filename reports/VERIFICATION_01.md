# Milestone 01 verification — 2026-10-29

## Local versus host evidence

Gustavo reported successfully running notebook 00 on his Mac after setup. His preflight showed Python 3.12.1 and Git 2.49.0. No direct Mac access, notebook-01 local execution, local package resolution or device experiment is claimed.

The following checks ran on the assistant's Linux/Python 3.12.14 host. Its restored environment had a missing Python executable link; `python3 -m venv --upgrade` repaired that local host environment while retaining the installed project packages. This was not a repair to Gustavo's Mac. Dependency consistency and scientific/dev imports passed afterward.

## Executed checks

| Check | Observed outcome | Scope |
|---|---|---|
| `python -m pip check` | No broken requirements | Installed host resolution only |
| `python -m pytest tests -q` | 12 passed | Circle-area identity, known scaling, conservation reconstruction, centered derivatives, local error scaling, bound direction, invalid scalar/array states |
| Notebook 00 | 6 code cells, one plot, zero cell errors | New process/fresh in-process ipykernel; clean source preserved |
| Notebook 01 | 11 code cells, three plots, zero cell errors | New process/fresh in-process ipykernel; independent of notebook 00 state |
| Notebook schema | Valid before and after execution | nbformat validation |
| Notebook-01 plots | All three rendered and visually inspected | Readable labels/units, distinct analytic/local curves, no measured-data implication |
| Four thesis source files | MD5 matched MIT listings | Confirms downloaded bytes; selected-section reading depth is documented separately |

Ordinary ZeroMQ notebook transport was blocked in milestone 00; no claim is made that this run exercised it or VS Code. Fresh in-process execution verifies cell behavior, not frontend/transport behavior. Executed notebooks, figure PNGs, source hashes and timings are under `reports/verification/`.

## Quantitative model checks, not hardware findings

The assumed 0.50 mm / 0.05 m/s operating point implies Q0=9.817477042468104e-9 m³/s, or 0.5890486225 mL/min. At fixed Q0 the assumed speed bounds imply an equilibrium diameter range 0.353553–0.707107 mm. A 10% speed increase gives 0.476731 mm (−4.653741%); a 10% flow increase at fixed speed gives 0.524404 mm (+4.880885%). These are algebraic consequences of the assumed equal-density map.

Analytic speed sensitivity is −0.005 s, agreeing with an independent centered difference. This slope's units do not make it a response time constant. The candidate lag model's poles are −4 and −0.5 per second only because tau_v=0.25 s and tau_d=2 s were assumed. No transient integration or controller comparison ran.

## Reproduce

From the activated project root:

```bash
python -m pip check
python -m pytest -q
python scripts/check_notebooks_inprocess.py
```

For the intended local frontend check, restart and Run All in each notebook using the project's .venv kernel. Notebook 01 must finish with `PHYSICS CHECK PASSED — assumed equilibrium model only; no control experiment.`

The milestone updater is separately checked against temporary copies of the original bundle: successful application with local notebook/environment/Git markers preserved, conflicting-file rejection before any writes, idempotent reapplication, and backup recovery-byte comparison. Exact packaging/update outcomes are recorded in `reports/verification/update_check_01.json` after those checks run.

No stability proof, real-device performance uncertainty, calibrated sensor model, current-device limitation or novelty claim follows from this milestone.
