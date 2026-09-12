# Repository Guidelines

## Session Continuity

At the start of each research/development session, read `docs/DEVELOPMENT_STRATEGY.md`
and `docs/SESSION_STATE.md`. Follow the adopted methods and current evidence gates.
Before ending, update session state with results, exact artifact paths, checks,
active Colab sessions/jobs, unresolved failures, and the next executable step.
Report progress to the user in Korean. Never treat missing measurements as passed
gates or silently relax selection thresholds. GPU execution uses the installed
Colab CLI; prefer existing project sessions and frugal T4 resources.

## Project Structure & Module Organization

LUMEN is a computational drug-discovery pipeline organized by workflow stage. Python scripts live under `src/`: `structure/` fetches and analyzes protein structures, `data/` collects ligand data, `scoring/` contains docking and ranking workflows, `generation/` creates and optimizes candidates, `md/` runs molecular-dynamics checks, and `config/` holds target definitions. Research decisions, manuscripts, and dated evidence belong in `docs/`. Generated datasets, models, and run outputs go in the gitignored `data/`, `models/`, and `results/` directories; preserve reproducibility through scripts and documentation rather than committing large artifacts.

## Build, Test, and Development Commands

There is no package build step. Create the main environment with `conda env create -f environment.yml`; use `conda env create -f environment-dock.yml` for smina/Open Babel docking tasks. Common entry points include:

- `python src/structure/fetch_structures.py` — download reference PDB structures.
- `python src/data/collect_chembl_ligands.py` — collect FKBP12 ligand data.
- `python src/scoring/train_affinity_model.py` — regenerate the affinity model.
- `python src/scoring/score_molecules.py cands.csv > scored.csv` — score a candidate set.

Scripts named `colab_*.py` are self-contained GPU workflows intended for Colab, not local macOS execution.

## Coding Style & Naming Conventions

Use Python 3.11+, four-space indentation, `snake_case` for functions, variables, modules, and output fields, and `UPPER_CASE` for constants. Keep scripts focused on one pipeline stage and retain the existing executable `main()` pattern. No formatter or linter is configured; follow PEP 8 and avoid unrelated formatting churn. Name research logs `docs/research-log/YYYY-MM-DD-topic.md`.

## Testing & Scientific Validation

The repository has no automated test suite or coverage target. Validate changes by running the affected script on a small representative input and checking its numeric or artifact gate. Record exact commands, outputs, thresholds, failures, and caveats in the dated research log; update `docs/PROJECT_LOG.md` when canonical results change. Do not reinterpret documented negative results as defects.

## Commit & Pull Request Guidelines

Recent commits use concise, imperative, outcome-focused subjects, such as `Add ...`, `Design ...`, or `Optimization program summary: ...`. Keep each commit to one reproducible work unit. Pull requests should explain the scientific or pipeline rationale, list commands run and gate results, link relevant issues or logs, and call out generated artifacts or environment requirements. Include figures or before/after tables when results or manuscript visuals change.

## Research Integrity & Configuration

Treat candidates as computational hypotheses, not validated drugs. Preserve applicability-domain warnings and distinguish pose generation, affinity ranking, selectivity assumptions, and experimental evidence. Never commit credentials, API keys, or large regenerated outputs.
