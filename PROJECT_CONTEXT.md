# Current project context

Updated: 2026-10-30 (America/New_York); exact UTC freeze/run timestamps retained separately.

## Purpose and local status

Gustavo is completing a reproducible laptop fiber-diameter regulation study inspired by FrED, to understand and defend in a possible research discussion. No device access, real measurements, meeting, affiliation or collaboration is confirmed. Materials-ai remains separate.

User reports notebooks 00–05 passed on his Mac. This is user-reported success, not direct UI inspection or a Mac package manifest. Local project is ~/Projects/fred-control-study with its existing .venv (earlier Python 3.12.1/Git 2.49.0). Preserve notebooks 00–04, environment and Git during the guarded 05 update. Notebook 06 remains the next local checkpoint.

## Core milestone 05 completed on host

Notebooks 00–05, reusable package, tests, scientific report, five evaluation figures, two-page PDF/editable meeting brief, five-minute walkthrough and prioritized validation plan exist. No optional notebook 06 is started.

configs/evaluation.json and docs/EXPERIMENT_PROTOCOL.md were frozen with scientific code hashes before evaluation in configs/evaluation_freeze.json. UTC freeze: 2026-10-30T03:50:40.016120+00:00. Every run verifies this guard; do not recreate/overwrite it. PI unchanged kp=0.5, ki=0.125/s, kaw=2/s; main filter tau=0.20 s unchanged. PI remains a conservative lowest-grid-corner choice under the 03 movement penalty, not a global/tracking optimum.

Six evaluation scenarios: nominal, slower lags, faster diameter lag, combined noise/delay/loss/burst, hypothetical continuous actuator residual dead zone (2.5 mm/s), and over-age delay. Eight independent unseen seeds 51001–51008 produce 96 primary runs/48 matched pairs; same seeds across scenarios intentionally provide common random numbers. Two additional predeclared half-dt audits give 98 manifests, not 98 independent replications. All traces/logs/metrics/failures are retained before plots.

## Findings that must be preserved

All 96 primary runs completed numerically with zero observed constraint violations, but ALL 96 failed the frozen regulation criterion (>25% time outside assumed ±10 micrometers). Mean outside fractions are about 59–68%. Neither fixed controller meets this target. No retrospective changes to gains, filter, criterion or scenarios were made.

Filtering reduces mean movement about 67–68% with usable feedback while slightly increasing RMSE (mean +0.18–0.20 micrometers) in nominal/slow/fast/dead-zone conditions, positive in all eight pairs each. Combined sensing mean RMSE difference is -0.307 micrometers, but five improve and three worsen; range [-2.349,+1.733] micrometers is observed variability, NOT CI. Over-age delay yields no fresh observations for either policy, identical trajectories and zero command movement; all 16 also fail the separate feedback criterion. No instability/stability or general superiority proof. Both predeclared dt audits pass their thresholds for one seed/scenario.

## Evidence limits

All physical/stress/tolerance/dead-zone values are analyst assumptions, not calibrated device statistics/safe limits. The two-lag dynamic law is not established by equilibrium conservation. No temperature/tension/cooling/spool geometry/jitter/state-dependent losses are modeled. Seeds characterize conditional synthetic randomness, not real-device/model uncertainty. Movement is not energy; outside tolerance is not scrap; simulated category counts are not physical failure probabilities. Prior FrED diameter control/filtering exists; selected methods review and summary-only limits are documented. No device-code commit/current hardware inspection or novelty assessment was added in 05.

Host checks: 73 tests, compile/pip consistency and fresh in-process-kernel notebooks. Standard transport/Mac 05 remain untested. See reports/VERIFICATION_05.md and raw simulated records.

## Next concrete action

Apply guarded milestone-05 update; run 73 checks and restart/Run All 05 with existing kernel. Explain the failed regulation target and numerical/regulation/information distinction. Read reports/final_report.md, MEETING_BRIEF.md/output/pdf/MEETING_BRIEF.pdf, docs/FIVE_MINUTE_WALKTHROUGH.md and docs/VALIDATION_PLAN.md. The minimum synthetic core is complete after local reproduction; no automatic advanced methods or contact. A new design would require separately declared development and NEW held-out evaluation traces, retaining this evaluation rather than tuning on it.

## Authorized optional milestone 06 and GitHub preparation

Gustavo explicitly requested notebook 06 and committing the whole project to a new GitHub repo. The core is complete; optional extension is now implemented separately, preserving original 05 scientific code/config/freeze and outputs/report/brief. No learned fit or added dependency. Capped hold versus nominal-model delayed acquisition correction/replay, fixed gain 0.5 and maximum raw-anchor age 1.0 s. Raw freshness remains 0.4 s; estimate validity and raw validity are distinct. Model uses assumed nominal flow/design lags and prior limited commands, never true flow/speed/state or evaluation overrides.

Separate two development probes, then a new pre-run extension freeze at 2026-10-30T04:13:53.684634+00:00. Evaluation: four scenarios/six new seeds, 24 common fixed-command probes plus 72 three-policy control runs. Model reduces probe RMSE at matched coverage in nominal/burst/mismatch, yet downstream tracking mean is slightly worse in nominal/burst and better in selected mismatch; all 72 still miss the unchanged regulation criterion. All 96 simulations complete/constraint-clean; over-age has zero estimator coverage and 18 availability-criterion failures. All paired/null results retained. 86 host checks; see VERIFICATION_06.md and VIRTUAL_SENSOR_REPORT.md.

Connected GitHub login verified as GustavoTrainottiCrispim02. Intended new repo fred-control-study, PRIVATE, no license. Available GitHub connector has no repository creation action and host gh is unavailable; no remote creation/push is claimed. Local Git checkpoint and portable bundle are prepared; GITHUB_PUBLISH.md gives Mac review/commit/publish instructions while preserving existing history/environment. Actual repository creation/push remains a user-authenticated step or an explicitly approved browser fallback; do not say it already exists.

## GitHub publication — current status, supersedes preparation notes above

On October 30, 2026 the user retried secure sign-in successfully. Private repository CREATED and complete prepared project committed on main at URL: https://github.com/GustavoTrainottiCrispim02/fred-control-study. Full snapshot commit 00c5cb16fa978e4caf9b3c0d01b7598439032306 has all 321 files and its Git tree exactly matches prepared local tree f034016bb318fcbed54a1d08d4ccb4fcaf3920aa. Follow-up publication documentation updates are recorded in Git. The original Mac environment/edits/history are untouched; local notebook 06 installation/run remains unconfirmed after a missing-installer-path report. The separate named milestone-06 update ZIP was supplied to resolve download/extraction ambiguity. Do not recreate the repo or force-push unrelated Mac history. GITHUB_PUBLISH.md now gives current-state guidance. No public visibility/license/Pages or physical validation.
