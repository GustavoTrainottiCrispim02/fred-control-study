# Milestone 05 host verification

Gustavo reports notebook 04 passed on his Mac. These checks ran on the separate Linux host, not his Mac. No real device measurement, deployment or physical validation was performed. The core synthetic study is now implemented; local notebook 05 remains a user checkpoint.

## Frozen before evaluation

Scientific freeze UTC 2026-10-30T03:50:40.016120+00:00; SHA-256 `b2eb1625f12e4951c32518613b3ec305ae3c70d0805b7fe214660476bda540e0`. configs/evaluation_freeze.json lists 12 scientific files. Each comparison checks those hashes and verifies the imported evaluation module belongs to this checkout. All run-manifest UTC timestamps follow the freeze; no scientific code/config/protocol changed after evaluation. The guard is a local reproducibility record, not external preregistration. Notebook interpretation/docs were written after results without changing scientific settings.

## Actual commands and checks

- `.venv/bin/python -m pytest -q`: **73 passed**. Includes independent dead-zone exponential/in-band/default-law checks, invalid parameter rejection, repeated/fine-grid trace equivalence, freeze mutation/overwrite protection, separate criterion semantics, command bounds and failed-pair/partial-flow failure retention. The first strict exponential test at dt=0.01 s just exceeded a 5e-11 m/s bound; refined test dt to 0.005 s before freeze, retaining evaluation/audit thresholds.
- `.venv/bin/python -m compileall -q src`: passed.
- `.venv/bin/python -m pip check`: no broken requirements. No core dependency added.
- `.venv/bin/python scripts/freeze_evaluation.py`: created once, before comparisons. Do not recreate the supplied file on install.
- `.venv/bin/python scripts/check_notebooks_inprocess.py`: all six source notebooks 00–05 executed in separate processes/fresh in-process kernels; code-cell counts 6/11/9/8/8/8 and figure counts 1/3/4/4/5/5, zero cell errors. This mode does not test ordinary ZeroMQ transport, VS Code or macOS. Earlier host standard socket limitations are documented in VERIFICATION.md.

The final source 05 has 17 cells/eight code cells/five figures. Its source hash and exact runtime are in reports/verification/05_frozen_robustness_evaluation_execution_linux.json; source cells are output-free, executed notebook and figures are retained beside it. An initial scratch builder invocation used host python lacking nbformat; reran with project venv before freezing/evaluation. No experiment setting was changed due to this tooling correction.

## Evaluation evidence, not a regulation pass

96 primary runs, 48 matched pairs, six fixed scenarios/eight new seeds; two extra prespecified half-dt numerical audits. All primary pairs eligible; all 98 complete numerically with zero observed constraint-violating rows. ALL 96 PRIMARY runs fail the assumed regulation criterion (>25% of [0,32) outside ±10 micrometers). All 16 over-age primary runs also fail the separate feedback criterion (>20% unavailable ticks); actually no observations are fresh. Regulation/availability failures are retained and do not count as computational failures.

Filtering lowers mean command movement about 67–68% with usable feedback. It slightly increases true RMSE in every nominal/slow/fast/dead-zone pair; combined has five negative/three positive differences, mean -0.307 micrometers, range [-2.349,+1.733]. Over-age policies are identical. No retuning/threshold change followed results; no physical failure probability, CI, stability or superiority claim.

Both declared deadband/51001 audits pass: PI/filtered RMSE absolute discrepancies ~0.00530/0.0000931 micrometers versus 0.1 limit, outside fraction 0.000625/0.0003125 versus 0.01, movement 0.000324/0.00000000620 mm/s versus 1. Audit covers one scenario/seed, not all numerical or physical uncertainty.

All primary/audit metrics, manifests and full compressed logs, plus all 48 primary traces are retained in simulated_05_linux/. Metrics saved before plotting. Rerunning frozen notebooks for final source verification reproduces the same deterministic trace outcomes; it does not create extra independent replicates. Fine-grid audit inputs reconstruct from the same named parent draws. Scientific/environment/trace hashes and runtime are explicit.

## Visual and update checks

All five evaluation figures inspected: units/axes/tolerance/range labels legible, fixed seed 51001 response examples, no claim of confidence intervals or hardware measurements. The two-page meeting PDF was text/page-count checked, rendered with Poppler and both pages visually inspected. Embedded fonts corrected initial renderer font-spacing problems; scientific content/settings unchanged. Editable brief, report, walkthrough and validation plan included.

APPLY_MILESTONE_05.py updates only hash-listed payload files, protects notebooks 00–04/.venv/.git, refuses changed originals and symlink/protected paths, backs up originals and rolls back copy failures. Verified on temporary milestone-04 copies: check-only makes no writes; locally modified notebooks 00–04 and environment/Git/unlisted markers preserved; new payload hashes match; original backups byte-identical; conflict rejected without writes; second application idempotent. See update_check_05.json. These installation checks do not imply the updater has run on Gustavo's Mac.

Archive CRC/content hashes/update payload and forbidden-directory exclusions are checked during packaging. No public remote, license, researcher contact or optional estimator was created.
