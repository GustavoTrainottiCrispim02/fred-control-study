# Limits of the completed synthetic core study

- No real device measurements, calibration or physical validation. All dimensional scales, lags, bounds, noise/loss/latency and tolerance criteria are assumed; selected source methods motivate mechanisms but do not calibrate them.
- Conservation supports the equilibrium map, not the assumed two-lag transient law. Temperature, tension, cooling, slip, feed/pulling coupling, transport and changing spool radius are omitted. The dead zone is one arbitrary continuous residual-band perturbation, not a measured motor effect or complete structural uncertainty.
- Gaussian additive diameter noise and independent validity losses omit pixels, bias, correlated/state-dependent failure and jitter. Age=latency at aligned ticks is an idealization. The filter's newest timestamp does not summarize memory age.
- PI is the conservative lowest-grid corner under a development movement penalty. Neither PI nor filter meets the frozen regulation target here. No post-evaluation retuning or broad stability/superiority claim is justified by successful integration.
- Eight seeds per six fixed scenarios yield descriptive conditional Monte Carlo variability. Ranges are not CI or physical confidence bounds; scenarios reuse seeds and are not independent plant-population draws. No time-row inference, physical failure probability, scrap or energy claim.
- All primary cases are computationally complete/constraint-clean, but intentional unit fixtures verify partial-failure retention. Observed absence of numerical failure is not proof of general numerical reliability. Two dt audits cover only one seed/scenario and fixed thresholds.
- Prior diameter PID/filtering exists. The methods review is selected-section and version-specific; some sources are summary-only, and no device code commit was inspected. Novelty remains unassessed. No present-team identity or affiliation claim is required for the generic meeting brief.
- Host execution is a fresh in-process kernel; local Mac notebook 05/frontend remains untested until Gustavo reports it. No hardware connection, safe deployment, endorsement or collaboration is established.

A new controller design requires new development work and later independent holdout traces; these evaluation outcomes must remain available, including the failed regulation target.
