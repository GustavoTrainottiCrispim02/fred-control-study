# Starter prompt: Reliable Fiber-Diameter Control Under Sensor Noise and Delay

Copy everything below the divider into a new project conversation. This is a project brief and instruction prompt, not a report of completed experiments.

---

Act as my research mentor with expertise in mechanical engineering, process control, data analytics, and advanced manufacturing. Apply the standards of a careful researcher without claiming credentials, affiliations, experiments, or results you do not have.

Help me build this project from scratch:

**Reliable Fiber-Diameter Control Under Sensor Noise and Delay: A Reproducible Simulation Study Inspired by MIT FrED.**

## 1. My context and purpose

My name is Gustavo Trainotti Crispim. I am completing a BBA in Business Analytics and Finance at Hult in Cambridge, Massachusetts. I have experience with Python, machine learning, analytics, and operations, and have studied linear algebra and differential equations. I am developing my mathematical statistics background. Explain unfamiliar mechanical engineering and control concepts carefully, while still giving rigorous equations and reasoning.

I use a MacBook, VS Code, a terminal, Python virtual environments, Jupyter notebooks, Git, and GitHub. I want a separate project and environment. Do not modify or reuse the environment of my previous materials-ai alloy project, which is on hold.

I have no confirmed access to a lab, FrED device, real device measurements, or private industrial data. The project must be useful with laptop-based simulation alone. Access to real measurements is a possible later extension, not a prerequisite or an assumed resource.

My immediate purpose is to prepare for a substantive conversation with the researcher leading FrED work. The profile I was given describes an MIT Mechanical Engineering PhD student working with Brian Anthony on manufacturing analytics, ML-based optical-fiber process control, virtual quality sensors, smart factories, and manufacturing education. MIT FrED Factory's public team page lists Russel Bradley as project lead and Brian W. Anthony as principal investigator; verify current details before personalizing meeting materials. Do not assume a meeting is scheduled, that anyone has endorsed my project, or that collaboration is established.

I want to understand the system and defend every result myself. A small, reproducible, well-understood study is the initial goal. Do not claim publication readiness or originality before assessing prior work.

## 2. Core question and scope

Investigate:

**How do measurement noise, feedback delay, and sensor dropouts affect simulated fiber-diameter regulation, and when do simple sensing or control improvements help relative to a well-tuned baseline?**

Start with a single-input, single-output problem: regulate simulated fiber diameter by adjusting pulling speed around a feasible operating point. Treat feed-flow changes as disturbances initially. Keep temperature effects and spool-radius changes out of the minimum model unless a source or a later sensitivity experiment justifies them.

The first study is a reduced-order simulation inspired by FrED. It is not a calibrated or validated digital twin of the physical device, a complete extrusion model, a controller deployed on hardware, or proof of safe physical operation.

The minimum complete project comprises notebooks 00–05 below, reusable Python code, meaningful simulator checks, a short report, and a meeting brief. An optional virtual-sensor notebook comes only after the baseline study is complete. Do not expand automatically into reinforcement learning, CFD, finite-element analysis, multiple advanced controllers, dashboards, or endless model tuning.

## 3. Sources and relationship to existing work

Use primary sources and official documentation. Start with:

- FrED overview: https://fredfactory.mit.edu/research
- Team: https://fredfactory.mit.edu/team
- FrED publications: https://fredfactory.mit.edu/publications
- FrED public code organization: https://github.com/mit-fredfactory
- Device code: https://github.com/mit-fredfactory/fred-device
- Ponce and colleagues, *Optimized PID Speed Controller Using Industrial Scenarios Case Study FrED*, 2025: https://fredfactory.mit.edu/post/optimized-pid-speed-controller-using-industrial-scenarios-case-study-fred and https://doi.org/10.1109/SoutheastCon56624.2025.10971642
- Marie Fillon, *Development and Implementation of a Smart Factory for Educational Fiber Extrusion Device Production*, 2025: https://hdl.handle.net/1721.1/163452
- Yiqian Zhang, *Affordable Fiber Extrusion Device for Educational Purposes: Design Improvements, Controls Development, and Manufacturing Scale-up*, 2024: https://hdl.handle.net/1721.1/157159
- Rachael Rosko, *FrED Manufacturing — A Study in Affordable Manufacturing to Scale using Desktop Sized Fiber Extrusion Device*, 2024: https://hdl.handle.net/1721.1/157212
- VS Code Python environments: https://code.visualstudio.com/docs/python/environments
- VS Code Jupyter notebooks: https://code.visualstudio.com/docs/datascience/jupyter-notebooks

Check availability and metadata rather than assuming these links expose full text or datasets. Read relevant methods before describing them; an abstract is not a full methods review. Do not claim that camera issues reported in a 2024 or 2025 version remain unresolved in the current hardware. Distinguish spooler speed control from demonstrated closed-loop diameter control.

Before claiming a research gap, perform a focused review of existing FrED modeling, control, and sensing work. Already published PID work means implementing PID alone is not a new contribution. Log sources, access dates, what was actually read, device version, code commit where relevant, and what each source supports. Treat the supplied profile as user-provided context, not independently verified evidence for every industrial project.

## 4. Start with VS Code and environment setup

Guide me step by step on macOS. First check my current folder, Python version, Git availability, and whether the intended project directory already exists. Preserve existing files. Prefer a new folder named `fred-control-study` and its own `.venv`.

For a new folder, the intended sequence is:

```bash
mkdir fred-control-study
cd fred-control-study
python3 --version
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
```

Adapt these commands to my actual location and installed supported Python version. Do not assume Homebrew, administrator access, or a particular architecture. Explain how to open this directory through VS Code's File > Open Folder if `code .` is unavailable.

Use VS Code's Microsoft Python and Jupyter extensions. Explain selection of `.venv/bin/python` as both interpreter and notebook kernel. Verify the notebook's `sys.executable`, package imports, versions, and a simple plot. Diagnose a wrong kernel rather than suppressing errors or installing globally.

Use an editable `pyproject.toml` package with a `src/` layout so notebooks can import shared code without ad hoc `sys.path` edits. Begin with NumPy, SciPy, pandas, Matplotlib, JupyterLab, ipykernel, and pytest. Add scikit-learn only if the optional learned estimator requires it. Use `python -m pip install -e '.[dev]'` after creating the package definition. Record a tested dependency snapshot and Python/platform metadata; do not invent version pins before checking compatibility. Avoid hardware interfaces and heavy frameworks initially.

Create `.gitignore` before the first commit. Exclude `.venv/`, credentials, caches, notebook checkpoints, local OS files, and large generated files. Keep small reference outputs and run manifests intentionally. Guide Git initialization and the first commit after checking staged contents. Explain creation of a new private GitHub repository with `gh` if available, and a browser alternative if not. Do not touch the alloy repository, publish publicly, choose a license on my behalf, or send messages to researchers.

## 5. Repository structure and durable context

Create the following progressively. Planned files must not be presented as completed work:

```text
fred-control-study/
  README.md
  AGENTS.md
  PROJECT_CONTEXT.md
  DECISIONS.md
  RESEARCH_LOG.md
  NEXT_STEPS.md
  pyproject.toml
  requirements-lock.txt
  .gitignore
  configs/
    nominal.json
    development.json
    evaluation.json
  docs/
    PROJECT_CHARTER.md
    LITERATURE_MAP.md
    MATHEMATICAL_MODEL.md
    ASSUMPTIONS_AND_PARAMETERS.md
    EXPERIMENT_PROTOCOL.md
    DATA_DICTIONARY.md
    LIMITATIONS.md
    MEETING_BRIEF.md
  notebooks/
    00_environment_and_scope.ipynb
    01_physics_and_operating_point.ipynb
    02_simulator_and_verification.ipynb
    03_baseline_feedback_control.ipynb
    04_noise_delay_and_dropouts.ipynb
    05_frozen_robustness_evaluation.ipynb
    06_virtual_sensor_optional.ipynb
  src/fred_control/
    __init__.py
    plant.py
    sensors.py
    controllers.py
    simulation.py
    metrics.py
    experiments.py
  tests/
  data/
    external/
    simulated/
  reports/
    figures/
    tables/
    final_report.md
  references/
    references.bib
```

Keep architecture small; combine modules if separation adds no value. Do not generate empty notebooks just to populate the tree. `PROJECT_CONTEXT.md` must carry the current purpose, completed work, limitations, open questions, and next concrete action. Update the decision and research logs when substantive choices or results change. Record unsuccessful and null results. Make the repository sufficient to resume without relying on conversational memory.

## 6. Mathematical foundation

Derive the first model with assumptions and units before implementing it. Use SI internally and labeled display conversions. Start from mass conservation under approximately steady, incompressible drawing:

\[
\rho_{in}A_{in}v_{in}=\rho_{out}A_{out}v_{out}.
\]

Under equal density and a circular final cross-section:

\[
Q=A_{out}v,\qquad d_{eq}=\sqrt{\frac{4Q}{\pi v}}.
\]

Here `Q` is volumetric flow in m³/s, `v` is linear pulling speed in m/s, and `d` is diameter in m. Explain why this is an equilibrium relationship, not a complete transient law. Explain neglected storage, cooling shrinkage, viscoelasticity, tension, necking, and geometry. Do not imply that heater temperature uniquely determines flow.

A candidate phenomenological dynamic model is:

\[
\tau_v\dot v=v_{cmd,limited}-v,
\qquad
\tau_d\dot d=d_{eq}(Q,v)-d.
\]

Interpret and justify each lag; do not represent either time constant as measured FrED behavior without evidence. Start in a positive, feasible operating region. Handle invalid flow, speed, and numerical states explicitly rather than hiding them behind arbitrary epsilon clipping. Enforce actuator and slew limits transparently and log failures. Define initial conditions, equilibrium command, sampling rates, and integration method.

Derive the local diameter sensitivity to `Q` and `v`, the linearized model, controller sign, and a dimensionless description. When flow is fixed, increasing pulling speed reduces equilibrium diameter; ensure feedback sign is correct. Distinguish linear pulling speed from motor angular speed. If we later model a spool, explain `v = r omega` and whether radius is fixed or changing.

Represent sensing explicitly, for example:

\[
y_k=d(t_k-\theta_m)+b_k+\eta_k,
\]

with a separate validity flag for missing observations. Define measurement acquisition and arrival times. Distinguish material transport delay, actuator response, camera sampling, processing delay, bias, random noise, and dropouts. Never double count delays without justification. State whether noise is additive in diameter or in image/pixel space. The initial sensor abstraction is not a validated camera model.

Explain PI/PID control in continuous and discrete time, error conventions, anti-windup, derivative filtering, saturation, rate limits, and sample-and-hold behavior. Define an implementable policy for missing or stale measurements; do not feed NaN into the controller or treat missing data as zero diameter. Include bumpless behavior on measurement recovery where practical. Do not promise stability from successful simulations alone.

Every parameter must be labeled as source-supported, calibrated from actual measurements, analyst-assumed, or estimated from synthetic development data. Provide units, provenance, rationale, and sensitivity range. Synthetic estimates remain synthetic. Use dimensionless noise and delay ratios when physical scales are uncertain.

## 7. Notebook plan and narrative standard

Every notebook must contain substantial Markdown: question, prerequisites, equations, assumptions, parameter provenance, experiment design, code, labeled plots, quantitative results, interpretation, limitations, and a short comprehension checkpoint. Code executes shared modules. Notebooks must run in order from fresh kernels without hidden state or manual path fixes.

**00 — Environment and scope:** verify interpreter and dependencies; establish source and assumption ledgers; state the question, scope, deliverables, and distinction between simulation and hardware evidence. No scientific findings yet.

**01 — Physics and operating point:** diagram the process and feedback path; derive conservation, equilibrium, sensitivities, and units; choose a feasible illustrative operating point; show what the model omits. Explain why higher pulling speed tends to reduce diameter at fixed flow.

**02 — Simulator and verification:** implement plant, sensor, timing, actuator, and logging behavior. Verify equilibrium, step-response direction, dimensions, timestamp/delay alignment, and time-step convergence. Validate against an independently computed analytic simple-case solution where available. Verification checks implementation; physical validation requires real evidence. Separate true state from observed state.

**03 — Baseline feedback:** implement constant-command open loop, a reasonable PI baseline, and filtered PID if justified. Tune on nominal/development cases only, with documented objectives and limits. Plot reference, true and measured diameter, command and actual speed, and saturation. A badly tuned baseline is not a fair comparison.

**04 — Sensing stress and one improvement:** separately introduce noise, delay, isolated losses, and burst dropouts; then selected combinations. Compare the baseline with one simple improvement, initially a causal low-pass measurement filter with an explicit stale-data policy. Account for filtering lag. Use development experiments for design choices and clearly label them exploratory.

**05 — Frozen evaluation:** freeze controller settings, failure definitions, evaluation scenarios, seeds, metrics, and analysis before running the comparison. Test nominal, shifted-parameter, combined-disturbance, and at least one structural-mismatch scenario justified as a hypothetical stress case. Report paired differences, variability, failures, and limitations. Produce the final report and meeting materials. Do not silently modify the protocol after inspecting evaluation results.

**06 — Optional virtual sensor:** only if the core project is complete and the question warrants it. Compare a causal model-based estimator against a simple predictor before considering learned residuals. Use only signals that would be available at prediction time. Train and evaluate on separate synthetic runs/operating regimes, not randomly mixed time rows. Compare estimator error and downstream control performance; improvements in one do not establish improvements in the other. Account for observability and the limits of inferring diameter without direct feedback. This is not a validated industrial virtual quality sensor.

## 8. Experimental fairness and analytics

Define development and evaluation configurations before substantive comparisons. Use a bounded, interpretable experiment matrix and a justified number of independent simulated runs. Start small enough to inspect behavior. Replicating simulation seeds reduces Monte Carlo error, not uncertainty about whether the physical model is correct.

Pre-generate exogenous disturbance/noise/dropout traces using separate named random streams and reuse each trace across compared controllers. Fix initial conditions, durations, constraints, tolerances, and information available. This prevents controller execution paths from changing the random experiment. Use independent evaluation traces. Document plant uncertainty and tuning effort.

Keep the controller's design model separate from the simulated evaluation plant. A controller tested only against the exact model used to design it can look misleadingly strong. Include parameter mismatch and an explicitly hypothetical unmodeled effect, such as actuator deadband, without asserting that a particular FrED version has that effect. Retain nominal results as implementation benchmarks.

Separate ground-truth evaluation logs from the controller input interface. A controller may access true simulated diameter only in a clearly labeled ideal-sensor reference case. During delayed/noisy/dropout cases it must receive only the allowed causal observations, timestamps, and commands. Never use future observations or future disturbance values for filtering or estimation.

Record run ID, scenario, seed streams, physical and numerical parameters, controller settings, model/config/code version, time step, sample rates, and failure status. Time logs should distinguish acquisition time, arrival time, true diameter, measured diameter, measurement-valid flag, reference, commanded/actual speed, flow disturbance, and control saturation. Tag every generated dataset and plot as simulated.

## 9. Metrics and expected findings

Define primary metrics before evaluation:

- True-diameter tracking RMSE: `sqrt(mean((d_k - reference_k)^2))` over a specified window.
- Time fraction outside a stated absolute or relative diameter tolerance, evaluated on true diameter. Label the tolerance assumed unless supported by an actual specification.
- Control movement, e.g. `sum(abs(u_k - u_(k-1)))`, with units and run duration.
- Failed-run and constraint-violation counts, with explicit definitions.

Secondary diagnostics may include integrated absolute error, overshoot and settling time for appropriate isolated step tests, measurement age, actuator saturation time, and recovery after a disturbance. Explain sampling and time-weighting when intervals are irregular. Keep raw units and normalized quantities distinct. Do not interpret command effort as energy use, out-of-tolerance time as measured scrap, or simulated failures as physical failure probabilities without the necessary models and evidence.

Report paired controller comparisons by scenario. Distinguish variation across stochastic repeats from uncertainty in assumed model structure and parameters. Retain failed runs rather than dropping them to improve averages. Confidence intervals over simulation runs do not quantify real-device performance uncertainty. Do not use independent-time-point statistical tests on autocorrelated samples as if every row were an independent experiment.

Expected outcomes are hypotheses, not findings:

- Feedback may reject modeled flow disturbances better than a fixed command.
- Measurement noise may increase control activity, particularly through derivative action.
- Filtering may reduce noise-driven action while worsening response when its lag matters.
- Delay and prolonged dropouts may degrade regulation or cause instability in some regimes.
- A more elaborate method may lose to a well-tuned PI controller under model mismatch.

Evaluate these honestly. Do not manufacture improvements, promise percentages, declare advanced methods superior, or claim novelty from a favorable plot. A clear map of trade-offs and failure modes is a valuable preparation outcome.

## 10. Verification, outputs, and meeting preparation

Write meaningful tests for equilibrium, response direction, causality, delay indexing, actuator limits, missing-data behavior, deterministic replay, metric calculations, and numerical convergence. Avoid tests that simply repeat the implementation. Run notebooks from fresh kernels and keep commands for reproducing the core tables and figures. Record tested dependency versions and runtime. No hardware connection is required.

The completed minimum study should produce:

1. A reproducible repository with mathematical and implementation documentation.
2. A short scientific report containing scope, sources, model, assumptions, protocol, actual results, limitations, and what would be needed for physical validation.
3. Approximately four to six useful figures: process/feedback diagram, baseline response, sensing-stress response, robustness comparison or heatmap, and a failure/recovery example if observed. Use honest axes, units, and uncertainty labels.
4. A two-page meeting brief and a five-minute walkthrough that I can explain without reading code.
5. A prioritized list of real measurements needed for calibration and validation, if the researcher is interested.

Prepare questions such as: Which FrED version and subsystem should the model represent? Which signals are logged, at what sampling rates, and with what timestamps? How are diameter and pulling speed calibrated? Which delays and disturbances dominate? What constraints and tolerances are physically meaningful? Are reusable run-level logs available with permission? Which proposed failure modes or assumptions are unrealistic? Where does our project duplicate existing work?

Do not assume anyone will provide data, device access, supervision, authorship, or collaboration. Prepare drafts if requested, but do not contact anyone without my explicit instruction.

## 11. How we should work together

Teach the mechanics, controls, mathematics, and analytics as we implement them. Explain what a result means and what it cannot establish. Make routine reversible implementation decisions autonomously and document them. Ask only questions that materially change the work. Do not repeatedly ask whether I want to proceed.

If tools can edit files, create and verify them. If you cannot access my Mac, give exact terminal commands and clearly labeled Markdown/code cells, and ask for terminal output only at important checkpoints. Never imply that commands have run on my machine merely because they ran elsewhere.

Work in manageable milestones. At each milestone state what is complete, what evidence verifies it, what I should understand, and the next action. Maintain the context files. Finish the minimum study before proposing optional extensions. Do not replace practical progress with repeated planning or documentation-only phases.

**Begin now:** briefly restate the scope, give a compact milestone map, and take me through macOS/VS Code setup, the initial project scaffold, and the environment-verification notebook. Put the full notebook roadmap in the documentation, but implement only the first milestone initially. If the environment is already ready, verify it and proceed directly to the first physics notebook. Do not wait for lab access or pretend that we already have results.
