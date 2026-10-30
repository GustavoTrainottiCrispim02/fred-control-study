# Frozen synthetic evaluation — protocol 05, version 1

This protocol and configs/evaluation.json are written before running evaluation comparisons. Freeze the scientific source/config files with scripts/freeze_evaluation.py; record their SHA-256 hashes and UTC timestamp in configs/evaluation_freeze.json. Every evaluation verifies this snapshot before constructing inputs. Changed scientific code or protocol requires an explicit new protocol/version and disclosure; never overwrite this freeze to make changed results look confirmatory. This is a local preregistration record, not an externally registered or tamper-proof record.

## Question and fixed design

Does the existing causal measurement filter reduce activity while preserving true-diameter tracking under unseen synthetic traces and selected model mismatch? The alternatives are the SAME PI alone and that PI wrapped in the existing filter. No gain, filter constant, objective or scenario selection follows results. PI normalized kp=0.5, ki=0.125/s, kaw=2/s; d0=0.0005 m, v0=0.05 m/s; control/sample period=0.1 s. Main filter tau=0.20 s. These inherit the conservative movement-penalized grid choice in 03 and prespecified filter in 04. No baseline optimizer, sensitivity search, new estimator or ideal-state controller is permitted here.

## Assumed design versus evaluation plant

All runs start at (v0,d0) with Q0=pi*d0^2*v0/4. Design lags (tau_v,tau_d)=(0.25,2) s, speed bounds [0.025,0.1] m/s, command slew 0.05 m/s². The evaluation plant receives the overrides below; controller scales/settings remain the design values. No calibration, real camera model, temperature, spool geometry or spatial transport law is introduced.

| Scenario | Plant change | Sensor standard deviation / d0 | Processing delay | Losses |
|---|---|---:|---:|---|
| nominal | none | 1% | 0.2 s | none |
| slow_plant | tau_v=0.5 s, tau_d=3 s | 1% | 0.2 s | none |
| fast_diameter | tau_d=1 s | 1% | 0.2 s | none |
| combined_sensing | none | 3% | 0.4 s | independent Bernoulli 5% per acquisition plus burst [10,11.5) s |
| deadband | continuous dead zone delta=0.0025 m/s | 1% | 0.2 s | none |
| over_age | none | 1% | 0.6 s | none |

The dead zone is an explicitly hypothetical structural perturbation, chosen to test a missing actuator effect, not a claim about any FrED device. Replace dv/dt=(u-v)/tau_v by sign(u-v)*max(abs(u-v)-delta,0)/tau_v. This is a continuous residual band, not hysteresis, backlash, command quantization or a measured motor law. delta=5% v0 is arbitrary. It leaves a possible command/actual-speed offset; diameter still follows the original assumed lag to sqrt(4Q/(pi*v)). Zero delta recovers the design law. Limits constrain the command and actual speed, not the unconstrained PI request.

## Traces and budget, fixed before comparisons

32 s runs, base dt=0.02 s, fixed reference d0. Flow multipliers: +18% on [4,13), -12% on [17,25), baseline otherwise. Multiply by (1+0.01*Z_b) with independent standard-normal flow draws held in 0.5 s blocks. Gaussian flow is never clipped: nonpositive flow must fail explicitly. The flow used in each block comes from that block's grid-start draw in the named flow stream; at dt refinement, use the same block index and parent draw, not new noise. These traces differ from development pulse amplitudes/times/seeds.

Eight independent seed units 51001–51008 per scenario; named PCG64 SeedSequence substreams noise=0, dropout=1, flow=2. No seeds overlap development (3101–3103 and 4101–4103). Same seed is intentionally reused across scenarios for common random numbers; do not treat scenario rows as independent samples of a population of physical plants. Within every pair, pre-generate once and reuse identical flow/noise/bias/validity arrays and fresh policy instances. A sensor sees its own run's true output plus the same exogenous noise; paired observed values need not be equal because controllers change the plant.

6 scenarios × 8 seeds × 2 policies = 96 PRIMARY runs, 48 pairs. Retain every run/trace/log/manifest and failed status. An additional TWO prespecified numerical-audit runs repeat only deadband/51001 at dt=0.01 s for both policies with identical physical-time exogenous inputs. Compare RMSE (absolute discrepancy <=0.1 µm), outside fraction (<=0.01), and total variation (<=1 mm/s). These are discretization checks, not extra independent replicates or controller selection. If an audit fails, report the concern and label conclusions provisional; do not silently refine the primary grid or rerun with revised thresholds.

## Causality and event semantics

Reuse SIMULATOR_PROTOCOL.md: acquisition, due arrivals, controller callback/decision, limiting/logging, then held-input RK4 integration. No extra control decision at terminal t=32. Measurement freshness means acquisition age <=0.4 s. At 0.4 s processing latency the aligned controller can receive fresh samples, while intermediate base ticks may be stale; this assumes exact alignment, without jitter robustness. Over-age delay cannot provide fresh data. Missing data are never zero diameter. The PI freezes I/holds prior limited command when stale and aligns I at recovery. The filter updates once per newly acquired valid observation, clears stale history and initializes from the first fresh recovery; metadata identify its newest contribution, not age of all memory. No truth, future flow, noise realization or future measurement enters a controller. A filtered observation adds phase lag even though raw timestamps remain unchanged.

## Metrics and failure definitions

Primary window [0,32) s; no warmup removal, terminal sample only closes integration coverage. Use left-endpoint true error and dt weights: RMSE=sqrt(sum(dt*e²)/32), outside fraction=sum(dt*1[abs(e)>10 µm])/32; tolerance=2% d0 is assumed, not a product specification. Command total variation=sum(abs(u_k-u_previous)) for base-grid commands at t<32, including the initial command transition from v0. Units m/s, displayed mm/s, over 32 s; movement is not energy. All primary differences are FILTERED minus PI: negative favors filtering for each lower-is-better metric. Do not trade metrics into a post-hoc score.

1. Computational failure: run status failed OR incomplete time coverage of the entire window. Preserve partial logs/reason/time; full-window metrics are null, never computed on a shorter success-only window.
2. Constraint violation: number of logged active rows violating finite positive diameter/flow, actual-speed bounds, limited-command bounds, or command slew. Numerical tolerance 1e-12 in SI units; a boundary saturation/rate-limit event is not itself a violation. Primary aggregates require zero violations.
3. Regulation criterion failed: on a computationally complete/constraint-clean run, true diameter lies outside ±10 µm for MORE than 25% of the window (>8 s). Exactly 25% passes. This is an assumed descriptive criterion, not safety/stability or observed scrap. Otherwise status is unknown, not a pass. Poor regulation remains in numeric comparisons.
4. Feedback-availability criterion failed: MORE than 20% of controller ticks lack a fresh observation. Report this separately, including startup; it is an assumed information-availability criterion, not numerical failure. On incomplete runs full-window classification is unknown. Saturation fraction and unavailability fraction are secondary diagnostics.

For each scenario show all 8 run-level pairs. Pair eligible for numeric differences means both full-window metrics exist and both constraint counts are zero; regulation/feedback criterion failures DO NOT exclude a pair. Any ineligible pair makes the all-eight scenario numeric summary null; explicitly report eligible denominator and failures instead of quietly averaging survivors. No arbitrary penalty imputation. Report per-policy failure counts, paired mean/sample SD/observed min/max and number of positive/negative/zero differences. With only 8 seeds, use descriptive variability, not a confidence interval, p-value or time-row test. A seed is the unit; serial samples are not independent replicates. Do not pool scenarios into a universal winner. These repeats quantify synthetic random variation conditional on six assumed settings, not physical model uncertainty or failure probability.

## Analysis, outputs and interpretation fixed in advance

Save metrics/paired differences/summaries/manifests/traces/full compressed logs BEFORE plotting. Plot 5 figures: process relationship and lag/dead-zone law; per-scenario paired RMSE/activity; tolerance/failure/availability; nominal and combined response seed 51001; structural-mismatch response seed 51001. This seed is selected before results, not a best/worst case. Report any null/mixed/failure results and the two-run numerical audit. Summaries support only the tested traces/settings. Prepare a short scientific report, two-page meeting brief, five-minute walkthrough and prioritized calibration/validation measurements. Existing primary-source review remains scoped to recorded methods; no new novelty/real-device/current-team claims or researcher contact.
