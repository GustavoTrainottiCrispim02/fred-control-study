# Five-minute walkthrough

## 0:00–0:40 — Question and scope

“I built a reduced-order fiber-diameter regulation simulator inspired by FrED. I wanted to understand when smoothing noisy feedback helps and when its lag hurts. I have no device data or deployment; this is a reproducible synthetic study, and prior FrED diameter feedback/filtering already exists.”

## 0:40–1:30 — Physics and allowed information

“At equilibrium, flow equals circular area times pulling speed, so higher pulling speed makes thinner fiber at fixed flow. I assumed separate actuator and diameter lags. Those lags and physical scales are uncalibrated. Controllers receive only arrived fresh observations and prior limited commands; true state is reserved for evaluation.” Show notebook 05 figure 1.

## 1:30–2:15 — Fixed design and fair experiment

“I developed a PI under an explicit tracking-plus-movement penalty; the lowest tested corner won, so I do not call it globally optimal. I fixed a 0.20 s causal filter before evaluation. It updates once per new acquisition, resets when stale and adds lag. I froze scientific code, six scenarios, eight independent seeds, metrics and failure rules before running 48 pairs.”

## 2:15–3:15 — Trade-off with actual numbers

“Nominal RMSE was 20.661 µm for PI and 20.853 µm with filtering; movement fell from 91.50 to 29.81 mm/s over 32 s. Combined sensing had mean RMSE difference -0.307 µm, but five seeds improved and three worsened, spanning -2.349 to +1.733 µm. These are observed seed ranges, not confidence bounds.” Show figure 2.

## 3:15–4:15 — Explain the failed target

“All 96 simulations completed without observed constraint violations, but all 96 failed my assumed criterion of no more than 25% time outside ±10 µm. Neither fixed design achieved the chosen target. At 0.6 s delay every packet was older than the 0.4 s freshness limit, so both controllers held nominal command; the filter cannot create fresh information. I kept the criterion and did not retune after seeing this.” Show figure 3.

## 4:15–5:00 — What is verified and what to ask

“Analytic/timing/causality checks and 73 host tests pass, and a prespecified half-dt audit passes for one structural case. That verifies code, not the real process. I would first ask which device/version/tolerance to represent, how diameter and linear speed are calibrated, and whether acquisition/arrival/command timestamps and permitted run-level logs exist. A later redesign needs fresh development and a new held-out evaluation.”

Practice without reading code: distinguish conservation from assumed dynamics; define a paired seed; explain filter lag despite unchanged timestamps; explain why execution success and regulation success differ; state one limitation before suggesting a next model. No researcher contact is initiated by this brief.
