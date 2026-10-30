# Initial literature map

**Milestone 01 update (2026-10-29):** the original screen below is historical. Selected full-text methods have now been read for Z24, F25, R24 and the additional PLC source S24. See [FOCUSED_METHODS_REVIEW.md](FOCUSED_METHODS_REVIEW.md) for exact sections/version boundaries and `references/source_access_01.json` for byte/access records. Entries labeled pending below reflect the initial screen; Ponce full methods and device-code revision review remain pending. Novelty is unassessed.

Access date: 2026-10-29 (America/New_York). This is a first source screen, not a completed literature review. Device version is unspecified unless noted. No code commit has been inspected. None of these sources has yet supplied a calibrated physical parameter to this project.

| Source | What was actually read | Supports / does not support |
|---|---|---|
| [FrED research](https://fredfactory.mit.edu/research) | Official overview text | Educational desktop fiber-drawing context; not this model's dynamics or hardware performance |
| [FrED team](https://fredfactory.mit.edu/team) | Leadership listing | Page lists Brian W. Anthony as PI and Russel Bradley as project lead/PhD student; not confirmation of a meeting or identity of the user-supplied profile |
| [Publications](https://fredfactory.mit.edu/publications) | First displayed listing | Existing 2025 PID and educational FrED entries; incomplete coverage, not a gap analysis |
| [Ponce et al. PID summary](https://fredfactory.mit.edu/post/optimized-pid-speed-controller-using-industrial-scenarios-case-study-fred) | Official summary and metadata only, not full methods | DC-motor speed-loop PID simulations; not demonstrated diameter-loop control or a reviewed parameterization. Listed SoutheastCon 2025, publication date 2025-04-25, DOI [10.1109/SoutheastCon56624.2025.10971642](https://doi.org/10.1109/SoutheastCon56624.2025.10971642) |
| [Device code](https://github.com/mit-fredfactory/fred-device) | Fetch attempted; retrieval failed | No code claims supported; inspect a revision later |
| [VS Code environments](https://code.visualstudio.com/docs/python/environments) | Relevant environment-selection sections | Select interpreter for Python; does not by itself prove notebook kernel selection |
| [VS Code notebooks](https://code.visualstudio.com/docs/datascience/jupyter-notebooks) | Setup, kernel selection, execution sections | Notebook kernel picker and fresh execution workflow |
| [Python venv](https://docs.python.org/3/library/venv.html) | Relevant creation/isolation documentation | Separate environment workflow; no assurance every scientific dependency works on every Python/platform |
| [PyPA pyproject guide](https://packaging.python.org/en/latest/guides/writing-pyproject-toml/) | Relevant package-definition sections | Standard package metadata/build configuration; local dependency compatibility still requires execution |

## Pending primary-source review (not read or metadata-verified in this milestone)

User-provided leads below require availability/metadata and full relevant methods checks. Titles/dates here are supplied leads, not independently verified citations:

- [FrED organization](https://github.com/mit-fredfactory): modeling/control/sensing repositories and device-version context.
- Marie Fillon (2025), *Development and Implementation of a Smart Factory for Educational Fiber Extrusion Device Production*: https://hdl.handle.net/1721.1/163452
- Yiqian Zhang (2024), *Affordable Fiber Extrusion Device for Educational Purposes: Design Improvements, Controls Development, and Manufacturing Scale-up*: https://hdl.handle.net/1721.1/157159
- Rachael Rosko (2024), *FrED Manufacturing — A Study in Affordable Manufacturing to Scale using Desktop Sized Fiber Extrusion Device*: https://hdl.handle.net/1721.1/157212
- Ponce et al.: full methods via DOI/IEEE; assess controlled variable, plant assumptions, tuning, sensing, delay treatment and evaluation.

For each methods review record source ID, full metadata, access date, pages/sections read, device version, code revision if applicable, signals, units, sampling/timestamps, assumptions, methods, limitations and exact supported claims. Historical sensing issues cannot be assumed to remain in current hardware. PID implementation alone is not a new contribution. The robustness question is a proposed study question; novelty is unassessed.
