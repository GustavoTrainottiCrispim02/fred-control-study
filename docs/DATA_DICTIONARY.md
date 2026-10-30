# Simulated logs and replay metadata — milestone 02

All outputs are simulated, in SI unless a plot explicitly converts units. Base-grid state rows are uniformly spaced. Each nonterminal row defines inputs on [time_s,time_s+dt). The terminal row does not define another interval. A failed run retains its last reached state and explicit failure row; do not silently drop it from later comparisons. CSV missing entries are blank/pandas NaN for storage; controller observations use Python None and validity flags.

## Base-grid state log

| Field | Unit / type | Meaning |
|---|---|---|
| time_s | s | Current integration/event tick |
| true_diameter_m | m | Ground truth for evaluation; never in the policy observation |
| actual_speed_m_s | m/s | Plant actuator state |
| flow_m3_s | m³/s | Pre-generated flow held on the following interval; terminal value is unused |
| reference_m | m | Diameter target supplied to policy |
| control_tick | bool | Policy invoked here; false at the terminal endpoint |
| applies_to_following_interval | bool | False for terminal row; failure row may not complete its indicated interval |
| observed_diameter_m | m / missing | Latest fresh valid packet value; missing once stale or before first valid arrival |
| observation_valid | bool | A fresh valid value is available, not necessarily a newly acquired sample |
| measurement_acquisition_time_s | s / missing | Acquisition time of last valid packet, including when it has since become stale |
| measurement_arrival_time_s | s / missing | Arrival time of that packet |
| measurement_age_s | s / missing | Current time minus acquisition time; includes processing delay |
| new_valid_measurement | bool | Latest fresh valid packet has not yet been consumed at a policy call; may remain true between control ticks |
| last_packet_valid | bool / missing | Validity of most recently delivered packet; distinct from whether a held value remains fresh |
| requested_speed_m_s | m/s | Raw policy request, held between control ticks |
| bounded_speed_m_s | m/s | Raw request clamped to assumed actuator bounds |
| limited_speed_m_s | m/s | Bounded command after discrete base-grid slew limiting, input to the motor-response lag |
| command_saturated | bool | Raw request exceeded bounds; not an actual-state violation |
| command_rate_limited | bool | Slew bound prevented reaching the bounded request this tick |
| held_due_to_missing | bool | Last policy decision held its previous request due to absent fresh data |
| failure_reason | string / missing | Recorded reason if run terminated during this tick/interval |
| simulated | bool | Always true |

## Acquisition packet log

| Field | Meaning |
|---|---|
| sequence | Zero-based acquisition index, unrelated to number of policy calls |
| acquisition_time_s | When true state was sampled |
| arrival_time_s | Scheduled acquisition time plus processing delay, even if beyond the run horizon |
| diameter_m | Noisy/biased positive diameter if valid, otherwise None |
| valid | Exogenous frame validity plus positive/finite reading check |
| reason | Empty for valid frame; dropout or nonpositive_or_nonfinite_measurement otherwise |
| delivered_in_run | True only if event loop actually delivered the packet before termination/end |
| simulated | Always true |

A frame with valid=False still yields an invalid packet at its scheduled arrival time. This is not a model of every kind of communication loss. Invalid packets do not replace the buffer's last valid value. Late arrivals beyond the run horizon remain logged but unavailable to the policy.

## Exogenous replay trace and manifest

`simulated_exogenous_trace.npz` contains flow at all base ticks and independent pre-generated noise, bias and validity at acquisition ticks. Arrays are read-only in the in-memory trace object. No random draws occur in the event loop. Reuse the trace with a fresh policy instance for paired runs. Different dt generally changes base-grid flow-array shape; convergence checks therefore use deterministic identical physical signals, not a redrawn stochastic path.

`simulated_run_manifest.json` records run/scenario, status, failure reason/time, complete nested physical/numerical/sensor/initial/reference settings, policy settings, named PCG64 seed streams, trace/config-policy-code definition hashes, source hashes, environment versions, timestamp, runtime and integration method. Invalid nonfinite policy metadata is retained as an explicit string in a failed-run manifest; it is not silently replaced by a feasible setting. Hashes identify the exact code/config/trace combination, independently of an optional Git commit.

The demonstration's hold wrapper contains no PI state. Reusing a stateful policy object across runs is not deterministic replay; instantiate a fresh policy for each run. Future PI implementations must record their gains, state initialization and recovery/anti-windup choices too.

No tracking score, tolerance-based yield/scrap estimate or physical failure probability is defined by these logging fields. Metric windows, time weighting and failure accounting will be defined before substantive controller comparison.

## Milestone 03 controller-event log and command feedback

A policy may optionally receive `observe_applied_command(previous_limited_speed, now)` immediately before a control call. The value is the preceding base-interval command after limits/slew, not actual plant speed. Truth/flow/future observations remain withheld. Existing policies without the callback retain their previous behavior.

`simulated_controller_log.csv` has one row per actual nonterminal policy call: time, requested speed, observation validity, missing-hold flag and simulated tag. PI adds phase (missing_hold/startup_alignment/tracking/recovery_alignment), normalized error (None while missing), dimensionless integral contribution, dimensionless back-calculation increment, and previous limited speed (m/s). Integral state may change at recovery to maintain command continuity; it is the command, not integral value, that is aligned continuously.

Run manifests also label study_stage. Development orchestration stores its protocol/config/analysis source hashes, all candidate metrics and the selected pair. Metrics time-weight intervals and exclude the terminal endpoint, record movement in m/s and preserve failed/incomplete-run counts with tracking fields missing. Do not treat CSV missing values as controller input or infer real scrap/energy from metric labels.

## Milestone 04 filter telemetry and stress records

The base state log's observed_diameter_m remains the raw buffer value supplied to the top-level policy. A filtered wrapper's controller log additionally records raw_observation_m, filtered_observation_m, filter_updated, filter_initialized and filter_tau_s. Acquisition/arrival/age metadata remain raw newest-contribution timestamps, not the effective age of the weighted filter history. Invalid/stale inputs remain None/invalid and reset memory. A held acquisition is never counted as multiple new filter samples.

simulated_primary.csv has each scenario/seed/policy metric, trace/definition hashes and baseline-settings hash. simulated_paired.csv contains filtered-minus-unfiltered raw differences and eligibility/failure counts. simulated_summary.csv reports per-scenario means/min/max; differences are missing if any pair fails. Counts distinguish deterministic cases (one pair) from stochastic cases (three traces only for noise/combined). simulated_sensitivity.csv retains fixed-tau sensitivity without parameter selection. All unique-run manifests are stored, including unsuccessfully completed runs if any. no_fresh_control_fraction is the fraction of actual controller calls without fresh data, not a physical failure probability.

## Milestone 05 frozen evaluation records

configs/evaluation_freeze.json records the pre-run scientific file hashes/UTC time. Each run manifest adds evaluation_freeze_sha256, evaluation_config_sha256, evaluation_code_sha256 and frozen_at_utc, plus all inherited nested config/seed/policy/status/runtime/source identifiers. Plant parameters now include actuator_deadband_m_s (0 by default), an assumed continuous residual band.

Under reports/verification/simulated_05_linux/ (bundled host) or simulated_05_local/ (Mac), simulated_primary.csv has all 96 run-level metrics and separate computational/constraint/regulation/feedback categories. Unknown classifications are blank, never a pass. constraint_violation_count counts active violating rows, not unique physical events. no_fresh_control_fraction covers the full expected control-tick horizon; incomplete runs are null.

simulated_paired.csv has 48 filtered-minus-PI differences and eligibility. A regulation/feedback criterion failure does not remove numeric pairs. simulated_summary.csv has expected/eligible denominators, mean/sample SD/observed extrema/sign counts and per-policy category counts/known denominators. If any pair is ineligible, all-eight numeric means/ranges are null. Counts with suffix _known identify classification coverage. There are no confidence intervals or physical failure probabilities.

simulated_numerical_audit.csv contains the two predeclared half-dt comparisons, discrepancies, thresholds and pass flags; these are not independent replicates. simulated_evaluation_record.json captures overall stage/runtime/count/freeze hash; simulated_run_manifests.json contains all 98 runs. Compressed simulated_state_logs.csv.gz, simulated_measurement_logs.csv.gz and simulated_controller_logs.csv.gz include run_id join keys and preserve all available rows including failures. traces/simulated_SCENARIO_SEED.npz stores each primary pair's flow/noise/bias/valid arrays. Seed streams are in its corresponding manifests. Fine audit inputs are reconstructed from the same named draws at the finer physical grid via evaluation_inputs(root,0.01); no new audit stochastic seed is introduced.

The flow constructor deliberately preserves 0.5 s physical blocks across the two steps. Packet noise/valid arrays are unchanged because sample times/count are unchanged. This is a specific refinement guarantee, superseding the general different-grid warning for these frozen evaluation traces only.

## Optional 06 virtual-sensor records

Core base logs/Observation stay unchanged. Wrapper controller logs add estimate_mode, estimate_m, estimate_valid, estimate_age_s, estimate_updated, raw_observation_valid, estimate_is_prediction and estimate_is_measurement=False. Acquisition/arrival metadata remain raw anchor provenance; estimate valid can persist after raw freshness under the explicit 1.0 s cap. An output remains an estimate even when raw input is fresh. Base state observation_valid is always RAW; PI telemetry/held flags explain which input was used. No true-flow/speed value enters the estimator API.

configs/virtual_sensor_freeze.json lists additional scientific hashes and the original evaluation-freeze identifier. Every 06 manifest adds extension freeze hash/time. simulated_probes.csv records each common fixed-command probe's computational/constraint status, expected/common usable ticks/coverage, raw-fresh fraction, conditional hold/model current-estimate RMSE, prediction-only errors/counts and paired model-minus-hold difference. Zero coverage means undefined error. simulated_primary.csv has 72 downstream control rows and separate raw feedback/estimate-unavailable fractions. Raw_PI has no estimate, so its estimate-unavailable fraction is null. simulated_paired_control.csv and simulated_summary.csv preserve model-minus-hold differences, descriptive SD/ranges and category/known counts; no CI/time-row inference.

All 96 manifests, full compressed state/packet/controller logs, per-tick probe estimates and 24 replay traces are retained in simulated_06_linux/ or simulated_06_local/. Trace joins use scenario/seed; run_id joins all logs/manifests. Development probe rows are stored separately and never included in evaluation summaries. Common usable masks must match for pure estimation comparisons.
