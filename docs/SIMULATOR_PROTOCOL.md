# Milestone 02 simulator contract, specified before implementation

The assumed equations remain tau_v dv/dt = u_limited-v and tau_d dd/dt = sqrt(4Q/(pi v))-d. The model is uncalibrated. This milestone implements and verifies it; it does not tune a feedback controller or run a frozen evaluation.

## Time grid and interval convention

Use fixed-step classical fourth-order Runge–Kutta (RK4) for continuous states [linear speed in m/s, diameter in m]. The base interval is dt=0.02 s initially. Input flow and limited command are held constant on [t_k,t_(k+1)). Duration, control period, sensor period and processing delay must be integer multiples of dt; reject incompatible configurations rather than rounding silently. A delay of zero is supported. This explicit grid restriction is a numerical design choice, not a device timing claim. Refinement uses aligned grids and identical physical schedules.

At each tick, in order:

1. The true state is the state already reached at this time; at t=0 use the configured initial state.
2. If acquisition is scheduled, sample current true diameter plus that frame's pre-generated additive noise and bias. Create a packet with sequence ID, acquisition time, scheduled arrival time and validity. A failed frame carries no numeric diameter. A nonpositive/nonfinite reading is also marked invalid; no epsilon/zero replacement is used.
3. Deliver packets scheduled to arrive now. A zero-delay sample can therefore be used now. Store valid packets only if they are newer by acquisition sequence. Invalid packets do not erase the last valid packet.
4. At a control tick strictly before the terminal endpoint, pass only a frozen Observation, reference and current time to the command policy. The observation contains latest fresh valid diameter, timestamps, acquisition-based age, new-valid-data indicator and last-packet validity. It never contains true diameter, speed, flow or future samples. Between control ticks the raw requested command is held.
5. At each nonterminal base tick clamp the raw command to assumed speed bounds, then slew-limit its change by R*dt from the previously limited command. At t=0 elapsed time is zero; a finite slew limit cannot cause an initial jump. With slew=None the bounded command is immediate. Log saturation and rate limiting separately.
6. Log state/measurement availability/commands/flow and then integrate over the following dt. At the terminal endpoint, acquire/deliver and log the terminal state, but do not invoke a policy, change a command or integrate another interval. Terminal rows are marked explicitly.

No prehistory exists: the sensor buffer starts empty. A positive processing delay means initially missing observations. Late packets beyond the run horizon remain in the acquisition log and are marked not delivered in-run. Delay models camera/processing arrival latency only. No separate spatial/material transport delay is included, and tau_d is not described as measured transport time.

## Freshness and missing data

Fresh means current time minus acquisition time is at most stale_after_s (inclusive, numerical time tolerance 1e-12 s). Age includes processing delay. The last valid value may be held while fresh, even when a newer packet is invalid. Once stale, the policy receives diameter=None and valid=False; missing data are never zero diameter or NaN input. Timestamps/age remain available for diagnosis. New-valid-data is tracked between actual policy calls, not between integration ticks.

A HoldOnMissing wrapper implements an explicit policy: keep its previous requested command while no fresh valid observation exists; invoke its wrapped policy again on recovery. Limiting still bounds/rate-limits changes on recovery. It has no PI integral state and is not a claim of bumpless recovery for a future PI controller. Open-loop verification schedules intentionally do not use the sensor and can operate without that wrapper.

## Assumptions for numerical demonstrations

Keep milestone-01 nominal d0=0.5 mm, v0=0.05 m/s, derived Q0, tau_v=0.25 s, tau_d=2 s, and speed bounds 0.025–0.10 m/s. Analyst-assume control/sensor periods 0.10 s, processing delay 0.20 s, freshness threshold 0.40 s and command slew 0.05 m/s². Nominal demonstration sensor noise/bias/dropout probability are zero; the timing example uses 5 micrometers additive diameter noise and a specified burst of invalid frames. Run duration 4 s is for verification. These values are computational/illustrative choices, not camera calibration, acceptable hardware constraints or an evaluation protocol.

Separate random streams have fixed names/IDs for noise, dropout draws and optional flow disturbances. Draw all arrays before a run, freeze them, and pass the same trace to any compared policies. Draws do not occur inside the controller or event loop. Dropouts here are invalid frame packets with scheduled arrival, not a calibrated communication-failure process. Positive Gaussian flow perturbations are not guaranteed: any invalid flow is retained and fails explicitly. No noise distribution is inferred from published plots.

## Verification plan and failure accounting

Verify equilibrium, independent constant-speed exponential diameter solution, independently solved coupled dynamics, step direction, acquisition/arrival alignment including zero delay, no future packet use, separate true/controller state, terminal convention, limits/slew, missing/stale/recovery behavior, named-stream independence, deterministic replay and time-step convergence. Invalid scenario flow, nonfinite requests or invalid integration states terminate a run with a recorded reason/time and retained preceding logs. Invalid configuration/trace dimensions are rejected before a run. Unexpected programming exceptions are not hidden as simulated failures.

Convergence must compare aligned physical traces on common times; changing dt while redrawing base-grid random noise would change the experiment. RK4's observed convergence in smooth unsaturated checks does not establish hardware validity or apply across discontinuities/rate-limiter changes without checking them. No controller-performance ranking or physical failure probability is estimated here.

## Milestone 03 extension

Immediately before invoking a policy, an optional callback provides the preceding limited command. It exposes no true state. An additional controller-event log records PI state/phase diagnostics. For the implemented PI, stale data freeze the integral and hold the limited command, then fresh recovery aligns the integral for command continuity; see BASELINE_PI_PROTOCOL.md for exact recurrence. Original hold-wrapper verification schedules remain unchanged. Run manifests distinguish verification/development stage, and existing event/integration/terminal semantics remain intact.
