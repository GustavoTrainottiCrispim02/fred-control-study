# Prioritized calibration and physical-validation questions

This is a proposed plan, not an authorized experiment or promise of data access. Confirm the device version, owner, approved procedures and meaningful study scope first. No commands should be deployed from this assumed simulator.

| Priority | Measurement or question | Why it changes the study | What a usable record would contain |
|---|---|---|---|
| 1 | Define device version, subsystem, actual quality tolerance and permissible operating envelope | Our ±10 µm/>25% and speed limits are arbitrary; meaningful targets precede controller claims | Version/build identifier, allowable setpoints/speed/slew and engineering rationale; no assumed safety authorization |
| 2 | Calibrate diameter and speed independently | Separate camera scale/bias from true diameter and command from achieved linear speed | Reference uncertainty, repeated stationary/moving references, pixels/diameter, linear speed, units, calibration dates |
| 3 | Instrument acquisition, processing, arrival and command/application clocks | Determines usable age threshold, latency/jitter/loss and controller sample rates | Clock relation/synchronization, per-frame validity/reason, timestamps, queue/backlog, processing load |
| 4 | Characterize actuator/flow response within an approved envelope | Tests lag/dead-zone/slip assumptions and feed-to-pull coupling | Requested/limited/actual speed, flow or mass/time with density assumptions, steady segments and permitted small changes, spool state |
| 5 | Record repeated disturbed runs and operating regimes | Separates random variability from parameter shifts, drift and state-dependent missing data | Run IDs, initial states, setpoints, events, temperature/tension/radius if available, raw missing flags and failures |
| 6 | Reserve entire runs/regimes for validation before fitting | Prevents synthetic/physical leakage and evaluates beyond the calibration model | Predeclared calibration/validation split by run/date/regime, fixed analysis and failure definitions, retained unsuccessful runs |

Questions for a discussion: Which prior experiments already answer these? Which of our assumptions are least realistic? Are timestamped run-level logs available with permission? Which controller/filtering comparisons would duplicate existing work? What should be removed from this minimal model before adding complexity?

If future logs become available, fit a small identifiable model on calibration runs, quantify metrology/timing uncertainty, check residuals/held-out prediction and then evaluate control under separately approved procedures. Repeated synthetic seeds cannot replace this process.
