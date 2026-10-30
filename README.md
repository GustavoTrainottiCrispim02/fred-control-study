# Reliable Fiber-Diameter Control Under Sensor Noise and Delay

A reproducible laptop simulation study inspired by MIT FrED. **Core milestones 00–05 plus optional notebook 06 implemented: physics/simulator checks, PI/filter development, frozen robustness evaluation and causal virtual sensing.** Neither controller met the assumed regulation target; physical validation remains pending.

Question: How do measurement noise, feedback delay, and sensor dropouts affect simulated diameter regulation, and when does a simple sensing improvement help a well-tuned baseline?

For a new checkout read [MACOS_SETUP.md](MACOS_SETUP.md), then run notebook 00. For the working milestone-05 checkout read [MILESTONE_06_README.md](MILESTONE_06_README.md), apply the guarded update and restart/run `notebooks/06_virtual_sensor_optional.ipynb`. Notebooks 00–05 and the environment are preserved. The complete roadmap is in [docs/NOTEBOOK_ROADMAP.md](docs/NOTEBOOK_ROADMAP.md); current progress is in [PROJECT_CONTEXT.md](PROJECT_CONTEXT.md).

## Quick start after extracting this new project

Use Python 3.12 if available; only the recorded Python/platform combination has been tested. Python 3.11+ is allowed by the package definition but not all such combinations have been verified.

```bash
python3 --version
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -e '.[dev]'
python -m pip check
python -m fred_control.environment
```

Stop if `.venv` already exists and inspect it rather than replacing it. `requirements-lock.txt` is a tested Linux dependency snapshot, not a macOS lock or a hash-verified lockfile. Resolve packages on your Mac first, verify notebook 00, then record your own snapshot as described in the setup guide. `src/` imports work through editable installation; do not edit `sys.path`.

## Status and boundaries

Implemented: notebooks 00–05; 73 checks; pre-run protocol/config/code freeze; 96 primary runs/48 matched pairs plus two numerical audits; report, five figures, two-page meeting brief, walkthrough and validation plan. All primary runs complete numerically/constraint-clean, but ALL miss the frozen regulation criterion (>25% time outside assumed ±10 micrometers). Filtering lowers movement while its tracking effects depend on scenario/seed. No settings changed after results. See [final report](reports/final_report.md), [verification](reports/VERIFICATION_05.md), [meeting brief](output/pdf/MEETING_BRIEF.pdf), and [protocol](docs/EXPERIMENT_PROTOCOL.md). Do not recreate/overwrite configs/evaluation_freeze.json; the notebook verifies it. Future redesign needs separate development and NEW holdout traces. Physical validation, real-device uncertainty and novelty remain unestablished.

No hardware interfaces, private datasets, ML frameworks, public repository, chosen license, or contact with researchers. Existing materials-ai work is separate. FrED inspiration does not imply affiliation, calibration, endorsement, or a digital twin.

## Optional fixed-design virtual sensor and GitHub checkpoint

Notebook 06 adds a capped hold/model estimator comparison on fixed-command probes, followed by unchanged PI control on new matched traces. Model estimation error improves conditionally on common coverage, while downstream tracking benefits vary; all 72 new control runs still miss the unchanged regulation criterion. Over-age coverage is zero/error undefined. No training, learned residual or core-05 change. 86 checks pass; see [extension report](reports/VIRTUAL_SENSOR_REPORT.md), [protocol](docs/VIRTUAL_SENSOR_PROTOCOL.md) and [verification](reports/VERIFICATION_06.md).

The private repository is now available at [https://github.com/GustavoTrainottiCrispim02/fred-control-study](https://github.com/GustavoTrainottiCrispim02/fred-control-study). Its complete 321-file snapshot was published on October 30, 2026, including notebooks 00–06, code/tests, scientific freezes, reports and intentional synthetic reference outputs. The published tree was verified against the prepared local tree. [GITHUB_PUBLISH.md](GITHUB_PUBLISH.md) explains how to use this existing repository while preserving the working Mac project. The downloadable bundle/older milestone notes describe the earlier preparation stage; do not create a duplicate repository or force-push unrelated history. No license or public deployment is selected.
