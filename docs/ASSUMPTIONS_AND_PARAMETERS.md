# Milestone 01 parameter ledger

All selected physical values below are **analyst-assumed**, or algebraically derived from assumptions. None is calibrated from actual measurements or estimated from synthetic training data. No parameter is asserted to be an actual FrED specification. `configs/nominal.json` is the machine-readable notebook-01 input.

| Symbol / item | Nominal value (SI) | Display | Provenance / rationale | Sensitivity or exploration range |
|---|---|---|---|---|
| d0 | 5e-4 m | 0.50 mm | Analyst-assumed convenient submillimeter teaching scale | Explore alternate operating points 0.3–0.7 mm later, with Q0 recomputed; not a claim all points are hardware feasible |
| v0 | 0.05 m/s | 50 mm/s | Analyst-assumed positive linear pulling speed | Alternate scales 0.025–0.10 m/s, Q0 recomputed |
| Q0 | pi d0²v0/4 = 9.817477042468104e-9 m³/s | 0.5890486225 mL/min | Derived from assumed d0,v0, not a third independent choice or measurement | Notebook sweep 0.5–1.5 Q0 at fixed v0; later stress levels unfrozen |
| tau_v | 0.25 s | 0.25 s | Analyst-assumed effective speed-response lag; chosen faster than diameter relaxation | Proposed 0.125–0.50 s; not yet a frozen evaluation range |
| tau_d | 2 s | 2 s | Analyst-assumed diameter relaxation lag for tractable dynamics | Proposed 1–4 s; no measured time constant |
| v_min | 0.025 m/s | 25 mm/s | Analyst-assumed demonstration bound strictly above the singular zero-speed regime | Nominal bound fixed for notebook 01; future feasibility sensitivity may use v_min/v0=0.25–0.75 |
| v_max | 0.10 m/s | 100 mm/s | Analyst-assumed demonstration bound including v0 in its interior | Future feasibility sensitivity may use v_max/v0=1.5–2.5 |
| Initial v,d,u | v0,d0,v0 | Nominal equilibrium | Proposed initial conditions for simulator handoff only | Disturbed initial-state scenarios not yet chosen |
| Equal density, circular section, negligible equilibrium accumulation | Structural assumptions | No selected density needed | Enable equilibrium map; do not imply exact transient mass conservation | Structural mismatch and real validation required later |
| Constant direct linear-speed actuation | Structural assumption | No spool radius selected | Avoid importing rpm/gearbox assumptions into SISO study | Evolving radius omitted; no-slip relation explained, not simulated |

Noise, bias, sensor/control intervals, processing/transport delays, dropout patterns, tolerance, rate limits, run duration, integration step, PI gains and filter constant are **not selected**. They must receive provenance/units/rationale/ranges at their implementation milestone. Future experiment settings will distinguish development from frozen evaluation.

Notebook-01 numerical checks use a relative finite-difference step of 1e-5 and an analyst-chosen near-equilibrium exploration, plus a wider static illustration. Those are computational demonstration choices, not sensor precision or hardware uncertainty. Reporting many digits in Q0 identifies reproducible algebra; it does not imply physical precision.

## Milestone 02 implementation assumptions (supersede the unselected list above for these items)

The original operating-point ledger remains intact. `configs/verification.json` now selects the following values for simulator checks only; they are all analyst-assumed numerical/measurement abstractions. None is source-calibrated or a frozen evaluation choice.

| Item | Nominal verification value | Rationale / sensitivity handling |
|---|---|---|
| Base RK4 step | 0.02 s | Resolve 0.25 s speed lag; compare aligned 0.10, 0.05, 0.025 s steps against independent integration |
| Verification duration | 4 s | Short enough to inspect every event; not a settling-time or evaluation-window specification |
| Control period | 0.10 s | Explicit sampled/held commands; proposed later sensitivity 0.05–0.20 s with aligned base grid |
| Sensor acquisition period | 0.10 s | Explicit frames independent of integration rate; proposed later sensitivity 0.05–0.20 s |
| Processing delay | 0.20 s | Makes acquisition/arrival distinction visible; tested 0, 0.10 and 0.20 s; not measured camera latency |
| Freshness threshold | 0.40 s since acquisition | Illustrates held/fresh/stale states; checked against delays both shorter and longer than threshold |
| Command slew | 0.05 m/s² | Assumed bounded command changes on the base grid; disabled explicitly for smooth analytic/convergence checks |
| Noise/bias/dropout probability | 0 m / 0 m / 0 in nominal verification | Isolate numerical/timing behavior rather than infer a camera error model |
| Timing-demo noise | 5e-6 m (1% of d0), Gaussian additive in diameter | Illustrative only; future stress ranges remain undecided |
| Timing-demo burst | Invalid frames acquired in [1.0,1.6) s | Deterministic demonstration; invalid packets arrive after the same processing delay |
| Demonstration seed | 20261029, named independent streams | Reproducibility identifier, not an estimated physical parameter |
| Domain | Positive speed, diameter and flow | Reject invalid states; retain failed run and reason rather than clip with epsilon |

Bias dynamics, transport delay, real camera/pixel formation, PI/PID gains, derivative/filter settings, tolerance, evaluation duration/scenarios and physical constraints remain unselected/unvalidated. Rate limiting is a discrete numerical actuator abstraction; time-step sensitivity near its changes must be considered separately from smooth RK4 convergence.

## Milestone 03 PI/analysis design choices

`configs/development.json` specifies analyst choices declared before search: 20 s development cases, the existing dt/timing/limits, 1 micrometer additive noise in disturbed cases, tolerance 2% of d0 (10 micrometers), and normalized movement weight 0.02. Search grid kp=[0.5,1,2,4,8], ki=[0.125,0.25,0.5,1,2]/s, fixed kaw=2/s; no extra search was run after inspecting results. These are development decisions, not physical specifications.

The selected synthetic-development settings kp=0.5, ki=0.125/s are recorded in baseline_pi.json. They reflect the fixed objective and lowest searched corner, not measured controller gains or tracking-only/global optimality. Design scales d0/v0 are defined separately from simulated plant settings; nominal-development use of matching scales does not test mismatch robustness. Evaluation scenarios/seeds, filter settings and real-device tolerances remain pending.

## Milestone 04 sensing/filter assumptions

Keep the recorded notebook-03 PI and physical/numerical model values unchanged. configs/sensing_stress.json predeclares additive noise 0 or 0.02d0 (10 micrometers), processing latency 0.20/0.40/0.60 s, scripted isolated/burst losses, 0.40 s acquisition-age threshold and seed IDs 4101–4103. These are exploratory synthetic stresses, not measured camera statistics or failure probabilities.

Main filter tau=0.20 s is an analyst design choice made before results (two sensor periods and 0.10tau_d); sensitivity tau=0/0.10/0.20/0.50 s does not select a new main value. Under uniform fresh h=0.10 s, the main EMA has low-frequency group delay about 0.154 s and IID-white variance ratio about 0.2449. These are sample-filter properties, not true-state tracking or physical sensing accuracy. Reinitialization/reset and preserved timestamps are explicit policies. Independent evaluation settings remain unfrozen.

## Milestone 05 frozen evaluation assumptions

configs/evaluation.json and docs/EXPERIMENT_PROTOCOL.md were frozen before comparison in configs/evaluation_freeze.json. All new physical/stress/threshold values below are analyst assumptions; PI was selected on synthetic development and the main filter inherited unchanged. No value is source-calibrated or measured. Historical “pending/unselected” statements above describe earlier milestones.

| Item | Frozen values | Rationale and tested range |
|---|---|---|
| Horizon and primary metric window | 32 s, [0,32) s | Includes startup, two disturbances and recovery; no warmup exclusion |
| Lags | design (0.25,2) s; slow (0.5,3) s; fast diameter (0.25,1) s | Selected mismatch corners, not a distribution of plausible hardware |
| Actuator residual dead zone | 0 or 0.0025 m/s (5% v0) | Hypothetical structural perturbation, no measured motor effect |
| Noise standard deviation | 1% or 3% d0 = 5 or 15 micrometers | Additive independent Gaussian acquisition noise, not image/pixel statistics |
| Processing delay | 0.2, 0.4, 0.6 s | Below, at and above fixed age threshold 0.4 s; no jitter |
| Losses | 0 or Bernoulli 5% plus [10,11.5) s burst | Assumed frame validity independent of actuation; not real failure probability |
| Flow | +18% [4,13), -12% [17,25); 1% standard-normal jitter held 0.5 s | Independent evaluation times/amplitudes; no clipping invalid flow |
| Seeds/budget | 51001–51008; 96 primary and two dt audits | Eight run units per scenario; descriptive SD/ranges, no CI or power claim |
| Regulation criterion | more than 25% time outside assumed ±10 micrometers | Chosen descriptive criterion, not a safety/yield/stability specification |
| Feedback criterion | more than 20% control ticks unavailable | Includes startup; different from computational failure |
| Numerical audit | dt 0.02 vs 0.01 s for deadband/51001/both policies | Same physical inputs; thresholds 0.1 micrometers RMSE, 0.01 outside fraction, 1 mm/s movement |

The fixed-gain evaluation does not cover all previously proposed sensitivity ranges, all plant uncertainty, biased/state-dependent sensors or infeasible operating conditions. Repeated seeds do not substitute for physical validation.

## Optional 06 assumptions

Causal hold/model comparison: fixed correction gain 0.5, raw-anchor maximum age 1.0 s, nominal flow/design lags and initial model state. No calibration/training/search. Prior command endpoint approximates its whole 0.1 s interval; internal speed propagation is analytic and diameter RK4 at 0.02 s. Raw freshness remains 0.4 s. Prediction validity is a policy, not a new measurement or covariance guarantee. Two nominal development seeds 6101/6102 and six new evaluation seeds 6301–6306; four selected regimes, 24 s horizons, estimation window [2,24), control window [0,24), ±10 micrometers/>25% criterion unchanged. Probe RMSE is conditional on explicitly reported common coverage, with zero coverage undefined. Actual unknown flow remains unobserved; no exact observability or physical validation claim. Full values/provenance in configs/virtual_sensor.json and VIRTUAL_SENSOR_PROTOCOL.md.
