# Optional milestone 06 — host verification and Git handoff

Gustavo reports notebooks 00–05 passed on his Mac and explicitly requests 06 plus a new repository/commit. These implementation checks ran on the separate Linux host, not his Mac. No device measurements, learned fit or physical validation.

## Scientific guards and scope

Original evaluation-freeze file/12 scientific files, source notebooks 00–05, prior 05 outputs/report/brief remain byte-identical to the supplied milestone-05 version. New work is in virtual_sensor.py/virtual_experiments.py and a separate protocol/config/notebook. Original 05 gains/failures remain unchanged.

Two 12 s development probe runs at seeds 6101/6102 check interfaces without selecting settings. Extension freeze created UTC 2026-10-30T04:13:53.684634+00:00, file SHA-256 4db7f3db98f79d56bca80e013dc3a2ff478e9adfd029b5e3639784bb1c12e290; all extension-evaluation run timestamps follow it. No frozen file/gain/cap/scenario/criterion changed afterward. Local pre-run hash snapshots are not external registration or tamper-proof audit records.

Both hold/model predictors receive only raw arrived observations and prior limited commands. Model Q/lags/scales stay nominal, regardless of actual flow/mismatch. Delayed acquisition-time correction replays past commands, never revises already issued estimates/commands, does not recorrect duplicates and obeys an assumed 1.0 s cap after the newest accepted raw anchor. Raw freshness is still 0.4 s. Estimate validity is not physical measurement freshness.

## Executed checks

- `.venv/bin/python -m pytest -q`: **86 passed**. Independent analytic delayed-correction/exponential and SciPy-quadrature model references; duplicate/cap/recovery/causality checks; truth-field changes cannot change estimates; future-observation changes cannot alter earlier outputs; unobserved-flow counterexample; zero-coverage/failed-probe handling; replay/new seeds and extension-freeze guards. Earlier physics/simulator/PI/filter/failure tests continue passing.
- `.venv/bin/python -m compileall -q src`: passed.
- `.venv/bin/python -m pip check`: no broken requirements; no added core dependency.
- Development probe constructor/scoring ran on two separate development seeds; both complete/constraint-clean. Output under simulated_06_development_linux/; not included in extension evaluation aggregates.
- `.venv/bin/python scripts/check_notebooks_inprocess.py 06_virtual_sensor_optional.ipynb`: fresh process/in-process kernel, eight code cells/five figures, zero errors in final run. Exact source hash/runtime in 06_virtual_sensor_optional_execution_linux.json. This does not check ordinary ZeroMQ transport, VS Code or Mac 06. Prior 00–05 source/execution checks remain applicable because their source and scientific dependencies are unchanged; they were not rerun merely to overwrite historical evidence.

An initial plotting cell had an escaped newline inside a label string and failed AFTER all evaluation records had saved. Corrected the presentation label, compiled all code cells and reran without scientific changes. Added actual-result Markdown afterward. Successful reruns reproduce the same frozen cases; they are not extra independent replicates.

## Actual outcomes and visual review

24 fixed-command probes plus 72 downstream runs (96 plant executions), four scenarios/six new seeds each. All computationally complete, zero observed constraint-violating rows. Model probe RMSE is lower in all six nominal/burst/mismatch pairs, with mean common coverage 100%/96.82%/95.91%. Over-age has zero coverage/undefined RMSE. Downstream model-minus-hold mean RMSE +0.280/+0.479/-0.483 micrometers for nominal/burst/mismatch, with mixed nominal/burst pair signs and all-negative mismatch pairs. Model lowers movement, but ALL 72 downstream runs still fail the unchanged assumed >25% outside ±10 micrometers criterion. All 18 over-age policy runs also fail the separate raw-feedback availability criterion. No threshold change or retuning.

All 96 manifests, full state/packet/controller compressed logs, per-tick probe estimates, 24 exogenous traces and raw paired/summary tables saved before figures. Ranges/SD describe conditional synthetic seed variation, not confidence bounds/physical failure probabilities. Original 05 outputs/report remain intact. All five figures inspected: units/coverage/undefined outage/error sign clear, finite cap/gaps visible, fixed example seed 6301, no inference of measured device truth or successful regulation from execution status.

## Guarded installation and Git preparation

APPLY_MILESTONE_06.py protects source notebooks 00–05/.venv/.git and updates only hash-listed payload files after checking original hashes. Backups preserve original bytes; conflicts stop before writes; copy failures roll back. Temporary-copy checks cover no-write preflight, modified earlier notebooks/environment/Git/unlisted markers, new payload hashes, byte-identical backups, conflict rejection without writes and idempotent second apply. See update_check_06.json. No updater execution on the Mac is claimed.

Prepared a local main-branch Git checkpoint and portable bundle, containing source/tests/configs/docs and intentional synthetic reference outputs; excludes environments, credentials, caches and local backups. Git attributes preserve LF scientific-file hashes and binary artifacts. Staged-path/size/credential-pattern review and Git integrity/bundle verification accompany packaging. The bundle can be cloned into a NEW separate path; it must not overwrite the user's working checkout/history. See GITHUB_PUBLISH.md.

Connected GitHub login verified as GustavoTrainottiCrispim02; intended PRIVATE fred-control-study, no license. Connector does not expose repository creation and host gh unavailable. Remote creation/push is PENDING, not claimed. Mac CLI/VS Code private-publish instructions are included; no public repository, Pages, contact or device deployment occurred.

## Publication follow-up — October 30, 2026

The earlier PENDING paragraph describes the prepared-download stage. Publication is now COMPLETE: private https://github.com/GustavoTrainottiCrispim02/fred-control-study, main snapshot commit 00c5cb16fa978e4caf9b3c0d01b7598439032306. GitHub creation/browser authentication was explicitly authorized; secure sign-in succeeded on retry. The 321-file remote Git tree equals local prepared tree f034016bb318fcbed54a1d08d4ccb4fcaf3920aa, establishing exact file identity including binary outputs and notebook 06. Follow-up documentation changes do not alter scientific files, freezes or computed results. Original prepared bundle/local root commit differs from remote initialization history; do not force-push unrelated Mac history. No credential data was committed. Mac 06 execution remains unconfirmed.
