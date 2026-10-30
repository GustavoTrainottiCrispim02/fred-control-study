# Decision log

## 2026-10-29 — Initial milestone

- Create a separate `fred-control-study` checkout and `.venv`; no reuse of the alloy project. Rationale: dependency and scope isolation.
- Implement notebook 00 only; retain all later notebooks as documented plans. The host being ready does not establish that Gustavo's Mac is ready.
- Use setuptools editable src layout and the requested light scientific stack. Add nbclient/nbformat to dev dependencies for fresh-kernel execution checks, not as scientific methods.
- Do not pre-pin untested dependency versions. Capture resolved, checked host versions after installation. Permit Python 3.11+ provisionally; document that only the recorded version/platform is tested. Recommend matching Python 3.12 for initial local setup if available.
- Record sources at the actual reading depth; initial web screening cannot justify a novelty claim or physical parameter choice.
- Keep physical parameters, configs, simulator tests, report and meeting outputs uncreated until the relevant milestone. No placeholder numerical results or empty notebooks.
- Provide Git/private GitHub instructions; do not create a remote or assume account identity. No license selected.
- After host TCP and IPC kernel launches were blocked, use a fresh in-process ipykernel in a new Python process to check notebook cells without OS sockets. Preserve both failed attempts in the verification log and leave ordinary VS Code execution as a local checkpoint. Do not describe this as a tested VS Code setup.

## 2026-10-29 — Milestone 01

- Accept Gustavo's report that notebook 00 passes locally. Record Python 3.12.1/Git 2.49.0 without inventing a Mac dependency manifest.
- Implement equilibrium physics and notebook 01. Candidate dynamics are derived but not integrated yet.
- Choose d0=0.50 mm and v0=0.05 m/s as illustrative analyst assumptions; derive Q0. Candidate lags and positive speed bounds are also assumed. Do not import thesis gains or sensing variance as calibration.
- Adopt e=y-r for the future PI sign convention: positive gain magnitudes increase speed for an apparently too-thick fiber. Gains, discrete policy and anti-windup remain undecided.
- Keep plant.py small: equilibrium/inverse/sensitivity helpers only. Add no dependency or path edits.
- Selected full-text methods establish prior diameter control and filtering. Keep device versions/reading depth explicit and novelty unassessed.
- Preserve notebook 00 and local outputs during installation. Update listed changed/new files only after original-hash checks; back up overwritten files. No remote repository, public publishing, license choice or researcher contact.

## 2026-10-29 — Milestone 02

- Record Gustavo's report that milestone 01 worked locally; preserve notebooks 00/01 and his environment during update.
- Specify SIMULATOR_PROTOCOL.md before implementation. Use held-input fixed-step RK4, integer-aligned acquisition/control/delay events and no implicit timing rounding.
- Order acquisition, arrival, policy call, command limiting/logging, then integration. Zero-delay current samples are usable; terminal endpoints have no additional command/integration interval.
- Model processing latency only, with no added transport delay. Age is since acquisition, not arrival. Invalid packets leave a last valid value usable only until its explicit freshness deadline.
- Pre-generate named independent PCG64 noise/dropout/flow streams. Reuse trace arrays and fresh policy instances for paired runs. No random draws inside event/controller paths.
- Clamp raw commands to positive bounds and slew-limit the command per base interval; distinguish this from actual actuator response. Invalid plant states/flow fail explicitly without epsilon clipping.
- Implement only verification command schedules and HoldOnMissing. No PI/PID gains, controller ranking or closed-loop stability claim yet. Future PI needs separate integrator/anti-windup/recovery design.
- Record scenario failures with reason/time and partial logs; reject malformed configuration/trace dimensions before starting. Retain intentional failure demonstrations as verification, not physical failure probabilities.
- Keep the existing dependency set. Fresh in-process kernels check host cell behavior; local VS Code notebook 02 remains Gustavo's next check.

## 2026-10-29 — Milestone 03

- Proceed to PI development at the user's request without asserting unreported local notebook-02 execution. Preserve notebooks 00–02 during update.
- Declare BASELINE_PI_PROTOCOL.md and development.json before search: 25 pairs/three traces, fixed normalized tracking-plus-movement cost and assumed tolerance. No new dependencies or evaluation data.
- Use dimensionless I/error and gain normalization. Add a causal callback containing only preceding limited command, plus separate controller-event logs. No true speed/flow/diameter enters PI.
- Freeze I and hold limited command while stale. Align I to preceding limited command at startup/recovery, skipping integration for that tick. Back-calculate consecutive-fresh tracking using previous request versus previous limited command.
- Keep kaw=2/s fixed as a design assumption. No PID derivative is justified for the minimum baseline.
- Retain fixed-objective selection kp=0.5, ki=0.125/s at the grid corner. Stronger choices track better with more activity; do not expand the grid/change weights after inspecting results or call this global optimality.
- Retain the null diagnostic: 3Q0 makes d0 equilibrium-infeasible, but selected gains did not activate saturation within the run. Unit recurrence checks do not turn that diagnostic into observed saturation recovery.
- Report raw paired development metrics and failure counts without time-row statistical tests/independent-evaluation claims. Tolerance is assumed and movement is not energy.

## 2026-10-29 — Milestone 04

- Record the user's report that notebook 03 passed locally. Preserve notebooks 00–03/environment during update.
- Predeclare SENSING_STRESS_PROTOCOL.md and the seven-case matrix before comparisons. Keep the recorded PI fixed. Choose main tau=0.20 s before results; inspect only the prespecified tau sensitivity, without selecting a new winner afterward.
- EMA updates once per new valid acquisition using its actual acquisition interval. Repeated held observations do not advance the filter. Preserve raw timestamps/flags; clearing on stale and reinitializing on fresh recovery prevents pre-outage history retention.
- Forward prior limited-command feedback to the unchanged inner PI. No true state/future data is exposed and no processing delay is silently doubled to represent filter lag.
- Use 22 paired primary runs and four additional sensitivity runs. Only noise/combined cases have three stochastic repeats. Report raw paired differences and ranges, not time-row tests or confidence intervals.
- Keep mixed/null outcomes: reduced noisy command activity accompanies slight tracking penalties in several cases; combined-case differences span both signs; smoothing cannot restore missing fresh information when processing delay exceeds the age threshold.
- Save all metrics/manifests before plotting; unsuccessful pairs cannot create success-only averages. Leave independent robustness evaluation and final freezing to notebook 05.

## 2026-10-29 — Milestone 05

- Record Gustavo's report that notebook 04 passed on his Mac; preserve notebooks 00–04/environment/Git during update.
- Freeze protocol, full evaluation matrix/thresholds/seeds and 12 scientific files before comparisons (UTC 2026-10-30 03:50:40). Reuse PI/main filter unchanged; no optimizer or new estimator. A local hash snapshot is not external preregistration.
- Evaluate six selected scenarios on eight new paired seeds, 96 primary runs plus two predeclared physical-input-preserving half-dt audits. Same seeds across scenarios provide common random numbers, not independent physical plants.
- Add one hypothetical continuous actuator residual band, zero by default; verify outside-band exponential/in-band hold independently. Do not assert a measured motor defect, hysteresis/backlash or FrED deadband.
- Declare numerical/constraint/regulation/feedback categories separately. Numeric aggregates require all eight eligible pairs; poor regulation remains included. No survivor-only averages, time-row tests, CI or pooled winner.
- Retain the failed target: all 96 exceed 25% time outside assumed ±10 micrometers. All still integrate with zero observed constraint violations. Activity reductions do not establish successful regulation; combined tracking effects are mixed and over-age filtering has no benefit. No post-evaluation retuning/threshold changes.
- Finish the core short report, five figures, two-page PDF/editable brief, walkthrough and validation plan. Generic meeting questions avoid unsupported current-team/affiliation claims. No optional 06, new methods review/novelty claim, contact or publishing. Future redesign needs separate development and fresh holdout traces.

## 2026-10-30 — Authorized optional 06 and GitHub checkpoint

- Gustavo reports 05 passed and explicitly requests 06 plus a GitHub repository/commit. Prior “no optional 06/no remote” decisions described earlier scope and are superseded only for this requested extension/private repository. No public visibility or license selected.
- Compare capped hold against a fixed-gain nominal-model delayed acquisition correction/replay, then compare their unchanged PI downstream. No learned fit/hyperparameter search/dependency, no change to original 05 scientific files or failed target.
- Use two separate development probes, then freeze extension code/protocol/config before four-scenario/six-new-seed evaluation. Store all 24 probes/72 control runs, conditional-on-coverage estimation and full-window control metrics. Do not reinterpret prediction as physical freshness.
- Keep nominal Q/design lags under mismatch, approximate prior control interval with the preceding callback command, and cap validity at age 1.0 s after an accepted raw anchor. These are analyst assumptions, not covariance-based uncertainty.
- Preserve mixed downstream effects and all 72 regulation failures despite probe error reductions; over-age has zero coverage/undefined estimator RMSE. No retrospective setting change.
- Verify GitHub identity through the connected account; prepare a local commit/bundle and private publishing instructions. Connector does not expose repository creation; host gh unavailable. No unverified remote/push claim, no overwriting existing Mac history/remotes.

## 2026-10-30 — Private GitHub publication completed

After explicit browser approval and a user-requested secure sign-in retry, created PRIVATE https://github.com/GustavoTrainottiCrispim02/fred-control-study. Used the connector for supported file/object/commit/ref operations. Published all 321 prepared files on main in snapshot commit 00c5cb16fa978e4caf9b3c0d01b7598439032306, whose tree exactly matches the local prepared snapshot. Follow-up notes distinguish this completed remote state from earlier pending-status artifacts. No credential material, .venv, cache or local backup was committed. Mac working files/history remain uninspected/unmodified. No public release, license or deployment was selected.
