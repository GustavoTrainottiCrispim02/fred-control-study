# Focused methods review — first pass, 2026-10-29

Purpose: check the proposed model and overlap with prior FrED controls/sensing work before notebook 01. This is a selected-section review, not an exhaustive survey or a novelty assessment. Bibliographic landing pages and full PDFs were accessed separately. Printed and PDF page indices coincide for the numbered pages below; Sakib has unnumbered pages, so its references explicitly use PDF indices. No source datasets, private data or device code revision were obtained.

## Z24 — Yiqian Zhang, September 2024

*Affordable Fiber Extrusion Device for Educational Purposes: Design Improvements, Controls Development, and Manufacturing Scale-up.* MIT MEng thesis, Brian W. Anthony, advisor. [Record](https://hdl.handle.net/1721.1/157159).

Read pp. 37–40 and 45–53, including equations 3.1–3.5 and Figure 3.20; checked the latter visually. The studied 2024 educational version uses local motor/heater loops and a diameter loop commanding motor speed. It derives an equal-density draw relation, calibrates camera scale using fishing line, and describes moving-average filtering and empirical PID tuning. Its open-loop observations include discrepancies from the theoretical map and winding-related drift. It also reports diameter tracking and a setpoint step test. This establishes prior diameter-feedback and filtering work; our comparison must acknowledge that overlap. Its device-specific conversions and gain values are not portable calibrations for our assumed SI model.

## F25 — Marie Fillon, May 2025

*Development and Implementation of a Smart Factory for Educational Fiber Extrusion Device Production.* MIT MEng thesis, Brian W. Anthony, advisor. [Record](https://hdl.handle.net/1721.1/163452).

Read Chapter 2, selected pp. 25–29, 32–34 and 39–43. Visually checked Table 2.1. The educational-system sensing study compares camera and laser measurements of nominal fishing line under stationary/moving conditions, and records frame throughput separately from valid diameter detections. Its image pipeline includes thresholding, edge/line detection and scale calibration. The reviewed tests show motion-dependent bias/variability and discuss lighting, processing load and vibration. These motivate separate modeled noise, bias, delay and validity mechanisms. They do not identify an independent Gaussian-noise distribution, a calibrated latency law, our assumed time constants, or current-device performance. A nominal fishing-line diameter is a reference with its own uncertainty, not an automatically traceable metrology standard.

## R24 — Rachael S. Rosko, September 2024

*FrED Manufacturing - A Study in Affordable Manufacturing to Scale using Desktop Sized Fiber Extrusion Device.* MIT MEng thesis, Brian W. Anthony, advisor. [Record](https://hdl.handle.net/1721.1/157212).

Read pp. 55–64 on motor characterization, modulation attempts and limitations in the studied 2024 build. The account links stopped/slow spooling, slack, image availability and unsuccessful modulation attempts; it also records implementation and feed-slip complications. This cautions against extending the equilibrium map toward zero speed or treating sensing failures as necessarily independent of actuation. We deliberately start within a positive assumed speed region. Independent dropouts in a later synthetic experiment will be an abstraction, not a replication of those physical mechanisms. These historical observations are not claims about the present FrED version.

## S24 — Gazi S. Sakib, May 2024

*Mechanical Design and Learned Control System Development of Fiber Extrusion Device on Industrial Programmable Logic Controller (PLC) Platform.* MIT MEng thesis, Brian W. Anthony, advisor. [Record](https://hdl.handle.net/1721.1/155900).

Read PDF pp. 63–71 and 80–81; visually checked Figure 5.3. This is a PLC research variant, distinct from the educational build. The reviewed architecture has temperature, motor-speed and outer diameter loops, with heuristic tuning comparisons. Different operating conditions accompany those comparisons, limiting attribution to tuning alone. The contents/abstract also identify learned-control work, but Chapter 6 methods were not reviewed here; no claim about its algorithmic performance is made. We keep our actuator lag as an explicitly assumed proxy rather than transplanting PLC gains or treating versions as interchangeable.

## P25 — Ponce and colleagues, SoutheastCon 2025

*Optimized PID Speed Controller Using Industrial Scenarios Case Study FrED.* DOI [10.1109/SoutheastCon56624.2025.10971642](https://doi.org/10.1109/SoutheastCon56624.2025.10971642). [Official summary](https://fredfactory.mit.edu/post/optimized-pid-speed-controller-using-industrial-scenarios-case-study-fred).

Only the official summary/metadata were read; IEEE returned a verification page, so the full methods were not reviewed. The summary describes DC-motor speed-loop simulations and scenario-weighted PID tuning. It is not the evidence used above for prior diameter feedback. No gains, model constants, or quantitative performance were imported from this paper.

## Current-scope conclusions and unresolved overlap

Mass-conservation drawing, diameter PID and measurement smoothing have precedents. This project's value at present is learning and a reproducible, bounded robustness experiment with explicit assumptions, timing and fair paired comparisons. Whether that experiment contributes anything new requires further review, including existing sensing-stress, delay/dropout and evaluation methods. No absence-of-work claim is supported.

A 2026 preprint, *Enhancing Manufacturing Processes through Control Education with MIT FrED Platform* (Angeles, Ponce, Bradley, Anthony), surfaced in the search. Only its indexed abstract/metadata were screened ([SSRN record](https://papers.ssrn.com/sol3/papers.cfm?abstract_id=6546472)); no methods claim is drawn from it. It belongs on the follow-up list before any novelty statement. Public device-code access remains pending; no commit/version was inspected.

## Decisions for our model

Use direct linear pulling speed and independent flow disturbance; derive equilibrium from conservation; treat two lags and physical scales as analyst assumptions. Distinguish true diameter from observed diameter and specify acquisition/arrival time later. Keep temperature and changing spool radius out of this milestone, while documenting their omissions. Do not estimate synthetic noise from a published plot or treat reported variability as only camera noise. A simple filter comparison is an extension of prior smoothing practice, not an invention.

## Reproducibility of source access

The handle redirect and normal download route failed during this session; MIT's public DSpace bitstream content API supplied the four thesis PDFs. Their MD5 checksums matched those displayed by MIT. Source metadata, checksums, selected page ranges and canonical bitstream URLs are in `references/source_access_01.json`. Third-party PDFs and screenshots are not redistributed in the project archive. This review contains original concise notes, not reproduced pages, code or tables.
