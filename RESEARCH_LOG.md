# Research log

## 2026-10-29 — Scope and initial source screening

Read the user-supplied starter prompt in full; preserved in docs/USER_PROJECT_BRIEF.md. Inspected official FrED research, team, publication listing and PID summary pages, plus official VS Code, Python venv and PyPA packaging documentation. Reading depth and support boundaries are in docs/LITERATURE_MAP.md. No full paper/thesis methods review performed. No simulation findings.

The device GitHub page fetch failed through the retrieval service. This is an access limitation of this attempt, not evidence the repository is unavailable or lacks useful code. No code revision inspected.

Initial host package inventory showed JupyterLab missing from the pre-existing host runtime. Created a separate environment and installed the project dependencies there. This is environment work, not a control experiment. Final verification commands and actual outcomes are in reports/VERIFICATION.md.

Environment verification outcome: editable installation and pip consistency passed. Ordinary TCP and local IPC notebook-kernel attempts both failed because this host prohibits the socket operations. A new Python process with a fresh in-process ipykernel executed all six code cells with zero cell errors and captured one plot. The independent dimensionless exponential check had maximum discrepancy 1.877e-10. Plot was visually inspected. This establishes cell execution in that mode, not ordinary transport, VS Code frontend behavior, Mac compatibility or fiber-control performance. Small evidence outputs and an actual dependency/platform snapshot are retained.

## Next research checkpoint

Read relevant FrED full methods before choosing device-specific modeling claims. Resolve the 2024/2025 thesis metadata and access; inspect public device code at a recorded revision if available. Track version-specific sensing observations without projecting old limitations onto current hardware. Report duplicate work, unsuccessful experiments and null outcomes as the project progresses.

## 2026-10-29 — Milestone 01 methods and equilibrium calculations

Gustavo reported notebook 00 ran successfully on his Mac after setup. Earlier preflight showed Python 3.12.1 and Git 2.49.0. No Mac package manifest or direct UI inspection was supplied.

MIT records resolved thesis metadata for Zhang 2024, Fillon 2025 and Rosko 2024. Search also surfaced Sakib 2024's distinct PLC variant and a 2026 education preprint. Ordinary thesis downloads failed with access/rate-limit responses; the official public DSpace content API supplied four PDFs whose MD5s matched MIT's listings. Selected methods and key figures/tables were reviewed, as recorded in FOCUSED_METHODS_REVIEW.md and source_access_01.json. IEEE returned a verification page, leaving Ponce 2025 summary-only. The preprint was screened only at abstract level; public device code still has no inspected revision.

Prior diameter feedback and smoothing are documented, beyond motor-speed PID. We derive our own SI abstraction with explicit assumed scales. Novelty remains unassessed.

Added notebook 01, equilibrium helpers, model/parameter documentation and nominal assumption config. Independent checks and fresh in-process execution evidence are in VERIFICATION_01.md. These are algebraic calculations, not transient control performance or physical validation. Integration/sensing/control implementation remains for later milestones.

## 2026-10-29 — Milestone 02 simulator verification

Gustavo reported milestone 01 worked on his Mac. No local manifests or direct UI inspection were supplied. Continued in a separate host checkout, repairing its missing interpreter link with venv upgrade; this did not touch his Mac.

Specified event/numerical/sensing/limit semantics before implementing the assumed two-lag plant. Added explicit command policies for verification, measurement buffering, pre-generated traces, simulation manifests and failure logs. No new empirical parameters or sources were imported. The prior review's physical/version limits remain.

Physics/simulator tests cover independent analytic and coupled references, time-step refinement, event alignment, causality, limits, stale/recovery behavior, replay and failed-run retention. An initial notebook harness expected ten code cells while the authored notebook had nine; corrected that bookkeeping expectation, then reran successfully. The intentionally invalid-flow case remains a failed simulation with logs/reason, not a discarded run. Exact successful checks, numerical discrepancies and limitations are in VERIFICATION_02.md.

No baseline tuning, substantive controller comparison, novelty claim or hardware validation occurred. The next milestone is PI design and documented development tuning, after Gustavo understands the simulator checks.

## 2026-10-29 — Milestone 03 PI baseline development

Read the official Python Control Systems Library cruise example's PI/anti-windup sections and the indexed author-maintained Feedback Systems PID chapter summary. Initial book/wiki routes and the direct chapter-page fetch failed; no full textbook chapter was reviewed. Used general tracking-discrepancy context only, with our own explicit normalized discrete/recovery rules and no imported vehicle gains or control-library dependency.

Declared the bounded grid, three development traces, objective/weight/window/tolerance and diagnostics before gain search. Added PI, causal command feedback and controller logs, independent recurrence/metric tests and development orchestration. An unmatched parenthesis in the initial orchestration module prevented its first import before any tuning ran; corrected it and ran compilation/notebook checks. Protocol and search budget were unchanged.

The fixed objective selected the lowest tested corner kp=0.5, ki=0.125/s, kaw=2/s. All 75 tuning runs and six comparison runs completed without observed simulated failures or constraint violations. Stronger gains reduced tracking RMSE but increased movement; all rows are retained. The selected pair improves RMSE on these same disturbed development traces, not unseen operating conditions.

The infeasible-flow diagnostic did not activate saturation; retained that null result rather than altering it/gains. The dropout diagnostic held commands/froze integral and aligned at 8.7 s recovery without a command jump. Details, raw numbers, source hashes and limits are in VERIFICATION_03.md and saved simulated records. No robustness evaluation, hardware result or novelty claim occurred.

## 2026-10-29 — Milestone 04 sensing development

Gustavo explicitly reported notebook 03 worked on his Mac. No local package manifest/direct UI inspection was supplied. Read the official SciPy lfilter parameters/initial-state/difference-equation documentation for an independent numerical reference; no new dependency or device-specific calibration was added.

Declared fixed PI, main tau, matrix/seeds, reset/timing behavior, metrics and sensitivity budget before comparisons. Implemented a new-acquisition EMA with preserved metadata, stale reset and callback-forwarding PI wrapper. Independent recurrence, scipy-reference, timing/causality, phase/impulse, tau=0 equivalence and over-age tests were added. Visual QA changed filter-only/sample-signal drawings to post-step plots so lines do not imply response before a sample arrives; numerical outcomes/settings were unchanged.

All 26 specified runs completed with no observed numerical failures or constraint violations. Filtering substantially reduced movement in noisy cases, while true RMSE rose slightly in several conditions. Combined-case mean improvement was not consistent in sign across its three traces. The over-age case retained no-fresh-feedback behavior and equal performance. Raw records, observed ranges and limits are in VERIFICATION_04.md and saved simulated outputs. No optimization/evaluation trace, hardware experiment, novelty or stability claim occurred.

## 2026-10-29 — Milestone 05 frozen evaluation

Gustavo reported notebook 04 passed locally. No new device data or source methods review was obtained; reused the selected-method notes with their access/version limitations. Proposed structural residual band is explicitly hypothetical, with our own stated equation and independent analytic checks. No project dependency was added.

Before evaluation, wrote EXPERIMENT_PROTOCOL.md/evaluation.json and source guards, then ran verification checks. A strict dead-zone exponential test at dt=0.01 s differed about 5.035e-11 m/s from its independent analytic value, just above a 5e-11 bound; refined the unit-test step to 0.005 s before freezing, preserving evaluation/audit settings. A notebook-builder invocation used the host python without nbformat; reran with the project venv before evaluation. These tooling/numerical checks did not consume evaluation data or change settings after results.

Frozen scientific snapshot UTC 2026-10-30T03:50:40.016120+00:00 precedes every run manifest. Executed 96 primary runs/48 pairs on six scenarios/eight unseen seeds, plus two prespecified numerical-audit runs. All primary windows complete and constraint-clean, but all 96 fail the assumed regulation criterion; 16 over-age runs also fail the feedback criterion. Filter reduces movement, slightly worsens RMSE consistently in four usable-feedback scenarios, yields mixed tracking differences under combined sensing, and cannot recover over-age information. Both dt audits pass. No gains/filter/scenario/criterion changed after outcomes.

Raw run-level records and full compressed logs/traces were saved before plotting. Inspected all five figures; created actual-result report, limitations, validation questions, five-minute walkthrough and two-page PDF/editable brief. PDF pages were rendered and visually inspected. Fresh notebook execution is host in-process, not Mac/standard frontend testing. Exact final verification and guarded-update checks are in VERIFICATION_05.md. No physical validation, novelty claim, new current-hardware/code review, contact or optional estimator.

## 2026-10-30 — Optional virtual sensor and GitHub preparation

Gustavo reported 05 passed locally and requested 06 plus a repository/commit. Read author-maintained Kantor sections on prediction/mismatch/correction for general context, not imported parameters/code; read official GitHub CLI/local import guidance. Source-depth notes in virtual_sensor_sources_06.json. Connected login verified. No device measurements or current-device code inspected.

Implemented fixed capped hold/model estimators with delayed acquisition-time correction and past-command replay, independent propagation/causality/cap/information tests, two development interface probes (no tuning), then a separate scientific freeze before extension comparisons. All 96 evaluation simulations complete/constraint-clean; model probe error improves at common coverage, downstream tracking is mixed, all 72 control runs miss the inherited assumed regulation criterion. Over-age has zero usable coverage and undefined estimator error. Saved all logs/traces/metrics/nulls before plots.

First notebook run saved scientific results, then hit an escaped-newline syntax error in a plot label; corrected label, compiled all cells and reran without changing frozen scientific settings. Eight cells/five plots verified in fresh in-process kernel; added actual-result interpretation after outcomes. All five plots visually inspected. 86 host tests pass; original 05 scientific files/notebooks/outputs/report/brief preserved. No learned fit, dependency, physical validation or superiority/novelty claim.

Prepared Git ignore/line-ending metadata, complete local checkpoint and portable bundle with reviewable source/tests/configs/reference outputs. Available GitHub connector lacks repository creation and host CLI is unavailable; supplied Mac private publishing guidance, preserving history/authentication boundaries. No remote creation or push is represented as complete without verification.

## 2026-10-30 — Private GitHub publication completed

After explicit browser approval and a user-requested secure sign-in retry, created PRIVATE https://github.com/GustavoTrainottiCrispim02/fred-control-study. Used the connector for supported file/object/commit/ref operations. Published all 321 prepared files on main in snapshot commit 00c5cb16fa978e4caf9b3c0d01b7598439032306, whose tree exactly matches the local prepared snapshot. Follow-up notes distinguish this completed remote state from earlier pending-status artifacts. No credential material, .venv, cache or local backup was committed. Mac working files/history remain uninspected/unmodified. No public release, license or deployment was selected.
