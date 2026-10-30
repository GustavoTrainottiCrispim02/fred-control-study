# Notebook 03: PI design and development protocol

Declared before running the gain search, 2026-10-29. This is a bounded baseline-development plan, not a frozen robustness evaluation. Physical parameters remain analyst assumptions. Do not change the search/scenarios/objective after reading results without logging a new development decision.

## Controller equations and information

Use normalized error epsilon=(y-r)/d0, normalized integral contribution I, and commanded speed u=v0(1+kp*epsilon+I). Here kp is dimensionless, ki and kaw are in 1/s, d0=0.0005 m and v0=0.05 m/s are fixed design scales, and r is the reference. Dimensional equivalents are Kp=(v0/d0)kp in 1/s and Ki=(v0/d0)ki in 1/s². A positive diameter error increases pulling speed, as required by the negative plant sensitivity. This is a PI controller: no derivative term or measurement filter is added.

For consecutive fresh controller calls with period Tc, use a current-error rectangular integral update:

I_k = I_(k-1) + Tc ki epsilon_k + Tc kaw (a_(k-1)-u_(k-1))/v0.

Here a_(k-1) is the last commanded speed after bounds/slew, available before this controller call. It is not true actuator speed. The tracking correction compensates for saturation/rate limiting of the command. Use kaw=2/s (tracking time 0.5 s) as an analyst design choice, not a borrowed device gain. Require kaw*Tc<=1 for a monotone scalar tracking-reset step. The correction uses the previous command discrepancy and is therefore causal; it is an explicit discrete approximation, not continuous-time actuator feedback.

The policy receives only Observation, reference/current time, and a callback containing the preceding limited command. No actual speed, true diameter, actual flow, future trace or plant object is supplied. Integrate a held-but-still-fresh measurement at each control tick; a new sensor frame is not required at every tick. The age/validity rule remains from notebook 02.

While observations are missing/stale: freeze I, request the preceding limited command, and skip error/back-calculation updates. At first valid startup or after a stale interval: set I=a_prev/v0-1-kp*epsilon and request a_prev, skipping integration for that one alignment tick. This provides command continuity for this implemented recovery rule; it is not a general closed-loop stability guarantee. The physical actuator state can still evolve while its command is held. Instantiate a fresh controller for each run.

## Design estimate and bounded tuning

The normalized local plant is approximately -0.5/(tau_d*s+1) when the faster motor lag is neglected. Choosing Ti=kp/ki near tau_d=2 s gives an interpretable initial center kp=2, ki=1/s and approximate continuous-time time scale 4/kp seconds. This estimate ignores sampling, delay, constraints and model mismatch; use it as a search rationale, not a stability proof.

Search kp in [0.5,1,2,4,8] and ki in [0.125,0.25,0.5,1,2]/s: exactly 25 pairs on three predeclared development traces (75 runs). kaw is fixed, not tuned. No derivative search, adaptive optimizer or automatic grid expansion. Select minimum mean objective; deterministic ties use smaller kp then ki. Report if the winner lies on a searched edge. A boundary winner is not an optimum outside the tested grid.

Development scenarios all run 20 s at dt=0.02 s with control/sensor periods 0.1 s, processing delay 0.2 s, age limit 0.4 s, original positive speed bounds and command slew 0.05 m/s². Start at nominal equilibrium and maintain reference d0. Design parameters are defined separately from the simulation config; these nominal-development cases use the same assumed nominal plant and cannot establish model robustness.

1. nominal: Q=Q0 throughout, zero sensor noise, seed 3101.
2. flow_pulse: Q=1.15Q0 on [4,12) s, otherwise Q0; additive diameter noise std 0.002d0 (1 micrometer), seed 3102.
3. flow_reversal: Q=1.10Q0 on [4,10), 0.90Q0 on [10,16), otherwise Q0; same noise scale, seed 3103.

Bias and dropout probability are zero in these tuning traces. Pre-generate each trace once with the existing named streams and reuse it for all candidates and both final policies. Constant command is v0, the exact nominal equilibrium command and the same initialization as PI. It is not granted measured disturbance feedforward. No evaluation seeds/scenarios are consumed or frozen here.

## Metrics/window/objective

Primary diagnostic window is [0,20) s, all nonterminal base-grid states with equal dt time weight. It includes startup and disturbances identically for each policy. True-state tracking RMSE is sqrt(sum(dt*(d-r)^2)/duration), in m; normalized RMSE divides by d0. An assumed relative tolerance 0.02*d0=10 micrometers defines out-of-tolerance fraction, not a measured product specification or scrap estimate.

Command movement is total variation of limited command in m/s, including the first window command's difference from its preceding command (initial v0 at t=0), divided by no time factor. Also report actual run duration, saturation fraction and failed-run/constraint counts. Raw request movement is not energy use. Constraint violations are rows with nonfinite/nonpositive flow/diameter/speed or actual speed outside assumed bounds, not requests that were successfully saturated.

Candidate objective: mean across the three scenarios of [RMSE/d0 + 0.02*TV_limited/v0]. Weight 0.02 is an analyst development trade-off fixed before the search. Out-of-tolerance time is reported but not optimized. A failed/incomplete run or constraint violation makes that candidate ineligible, with failure counts retained; do not average only its successful scenarios. No time-row independence tests or confidence intervals are computed. These three runs are design cases, not evidence of general performance uncertainty.

## Post-selection diagnostics, not retuning cases

Keep the selected gains fixed. Show one deterministic infeasible-flow case (3Q0 on [4,12) s; nominal speed required for d0 exceeds the upper limit) to inspect integral tracking/saturation/recovery. Show one missing-data case using flow_pulse with invalid frames acquired in [7,8.5) s to inspect held command, frozen integral and recovery alignment. These are illustrative development diagnostics, not an independent evaluation set or tuning objective. Do not retune after them unless an implementation defect is found and explicitly recorded.

## Reading and limits

For general anti-windup context read the official Python Control Systems Library cruise-control example, PI/anti-windup sections: https://python-control.readthedocs.io/en/latest/examples/cruise.html (accessed 2026-10-29). It illustrates returning actuator-limit discrepancy to integral state. Our normalization, discrete recurrence, slew feedback and missing-data rules are explicitly specified here; its vehicle gains/results are not imported. The author-maintained Feedback Systems PID chapter summary was also inspected: https://www.cds.caltech.edu/~murray/FBS/Chapter_10_-_PID_Control.html . Full textbook methods were not reviewed this milestone.

Prior FrED diameter feedback/filtering is already documented. PID's derivative action and filtering remain conditional extensions; PI supplies a smaller baseline for the present disturbance-rejection question. No claimed novelty, stable hardware operation or superiority under unknown plant dynamics follows from development tuning.
