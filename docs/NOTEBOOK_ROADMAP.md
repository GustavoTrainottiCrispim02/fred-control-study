# Notebook roadmap — core notebooks 00–05 now exist

Milestones 01–02 include physics/methods review and the assumed transient simulator with timing/limits/sensing verification. Milestones 03–04 add documented PI/sensing-filter development comparisons; independent frozen synthetic robustness evaluation is now complete on the host; physical validation remains pending. Historical creation plans below are completed only where the current context/verification records say so.

Every notebook must include the question, prerequisites, equations, assumptions/provenance, design, executable shared-code calls, labeled plots, quantitative output, interpretation, limitations and comprehension questions. Restart and run from a fresh kernel; no manual import-path edits.

| Notebook | Work and teaching objective | Completion evidence |
|---|---|---|
| 00 environment and scope | Interpreter/kernel, scientific stack, editable package, plot and independent numerical smoke check; source/assumption ledgers; simulation versus evidence | Fresh-kernel execution and exact platform/dependency record; no scientific findings |
| 01 physics and operating point | Feedback/process diagram; mass conservation; equal density/circular section; equilibrium, SI units, local derivatives, controller sign, linearization and dimensionless variables; distinguish linear and angular speed | Feasible illustrative operating point with provenance; explain equilibrium versus transient law and omitted physics |
| 02 simulator and verification | Positive plant states, assumed actuator/diameter lags, transparent actuator/slew constraints, sampled sensing/commands, acquisition/arrival times, delays, validity flags and logging | Equilibrium/direction/units; independent analytic simple case; causal delay indexing; limits/dropouts/deterministic replay; time-step convergence; true/observed separation |
| 03 baseline feedback | Constant-command baseline; continuous/discrete PI, error convention, anti-windup, saturation/rate limits and sample-and-hold; filtered PID only if justified | Tune only nominal/development cases using documented objectives/budget; plot reference, true/measured diameter, command/actual speed, saturation; demonstrate reasonable baseline |
| 04 sensing stresses and one improvement | Separate noise, delay, isolated losses, burst dropouts then selected combinations; causal measurement filter and explicit stale-data/recovery policy | Exploratory development comparisons with identical pre-generated exogenous traces; account for filter lag; no advanced-method superiority assumptions |
| 05 frozen robustness evaluation | Freeze protocol/settings/metrics/seeds; nominal, shifted parameters, combined disturbances and hypothetical structural mismatch such as actuator deadband | Independent paired evaluation runs; retain failures; per-scenario differences/variability; reproducible figures/tables, short report and meeting materials |
| 06 virtual sensor, optional | Causal model-based estimator versus simple predictor; learned residual only if warranted | Only after 00–05; split synthetic runs/regimes, no future signals, evaluate both estimate error and downstream control; no industrial validation claim |

## Documents and code created progressively

Milestone 01 has created MATHEMATICAL_MODEL.md, ASSUMPTIONS_AND_PARAMETERS.md, configs/nominal.json and equilibrium-only plant.py. Milestone 02 has added DATA_DICTIONARY.md, SIMULATOR_PROTOCOL.md, verification config and plant/sensor/policy/event-loop behavior. Milestone 03 uses development.json and the predeclared BASELINE_PI_PROTOCOL.md; the frozen EXPERIMENT_PROTOCOL.md remains for the evaluation milestone. Before 05: frozen evaluation config, full protocol, code/config identifiers and run-manifest schema. After actual evaluation: LIMITATIONS.md, reports/final_report.md, figures/tables and MEETING_BRIEF.md. Those later documents/results remain planned.

Use small modules; combine where separation adds no clarity. Tests will verify behavior independently, not simply repeat implementation. Add controllers/metrics/experiments modules only as their milestones require them.

## Experimental commitments to preserve

SI internally; each parameter labeled source-supported, measured/calibrated, analyst-assumed or synthetically estimated, with units/rationale/sensitivity range. Distinguish equilibrium draw relation from an assumed dynamic law. Never clip invalid flow/speed silently. Keep temperature and evolving spool geometry out initially.

Define sensor acquisition, arrival and controller event ordering explicitly; distinguish transport, processing, actuator and sampling effects without double counting. Noise initially additive in diameter; no camera-validation claim. Missing observations have a validity flag, never zero diameter or NaN controller input. Specify stale-data timeout and practical bumpless recovery before implementation.

Separate design model from evaluation plant. Use named independent random streams for disturbance/noise/dropout generation; pre-generate and reuse identical exogenous traces across each paired controller run. Keep evaluation traces independent of development and freeze all decisions before comparison. Include hypothetical structural mismatch with explicit justification, not as a fact about FrED.

Primary evaluation: true-diameter RMSE over a prespecified window; time fraction outside an explicitly assumed tolerance; command total variation with units/duration; failed-run and constraint counts. Declare failure definitions, initial states, windows and time-weighting in the frozen protocol. Secondary diagnostics: IAE, valid isolated-step settling/overshoot, age, saturation and recovery. A simulation seed is the experimental unit; autocorrelated time rows are not independent replications. Confidence intervals describe simulation variability only. Control movement is not energy and out-of-tolerance time is not measured scrap.

Run manifests must capture run/scenario ID, named seeds, physical/numerical parameters, controller settings, config/code identifier, integration/control/sensor intervals, runtime and failure status. Logs must distinguish acquisition time, arrival time, true state, valid measurement, reference, flow, command/actual speed and saturation.

## Minimum final outputs, still planned

A reproducible repository; short scientific report; four to six labeled simulated figures (process/feedback, baseline, sensing stress, robustness and failure/recovery if observed); two-page meeting brief; five-minute walkthrough; prioritized calibration/validation measurements and questions. Do not assume data sharing, supervision or collaboration. No automatic expansion into RL, CFD, finite elements, multiple advanced controllers or dashboards.

## Milestone 05 completion record

The historical plans above are now implemented for 00–05. Frozen protocol/evaluation inputs/scientific snapshot, 96 primary paired runs plus two numerical-audit runs, complete logs/traces/metrics, reports/final_report.md, five evaluation figures, docs/LIMITATIONS.md, MEETING_BRIEF.md and output/pdf/MEETING_BRIEF.pdf (two pages), docs/FIVE_MINUTE_WALKTHROUGH.md and docs/VALIDATION_PLAN.md exist. Host verification is in reports/VERIFICATION_05.md. Core completion means a transparent synthetic study, not favorable outcomes: all 96 miss the frozen assumed regulation target despite numerical completion/zero observed constraint violations. No retrospective tuning or optional 06 is performed.

## Optional 06 now implemented at explicit request

After Gustavo reported 05 passed, 06 adds causal capped hold/model estimation, delayed-acquisition correction/replay, fixed-command probe accuracy with explicit coverage, and downstream PI comparison. Two development probes are separated from frozen four-regime/six-new-seed evaluation. No learned fit; 96 evaluation plant executions comprise 24 probes and 72 control runs. Model probe accuracy improves but downstream results vary and all 72 miss the same assumed regulation target. Original 05 remains unchanged. See VIRTUAL_SENSOR_PROTOCOL.md and reports/VIRTUAL_SENSOR_REPORT.md. No further automatic expansion.
