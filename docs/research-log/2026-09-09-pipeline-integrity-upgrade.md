# Pipeline integrity upgrade (2026-09-09)

## Scope

User requested an upgrade after inspection of the script dependencies. This work
strengthens model-domain propagation and MD provenance. Existing uncommitted work,
historical scored CSVs, and MD logs were preserved. No new GPU simulation or biological
validation was performed.

## Model and downstream changes

- Both RF artifacts embed their exact reference SMILES, source ligand CSV SHA-256,
  schema version, and a shared training ID. The classifier references its 705 training
  positives; the potency model references its 512 direct-binding training ligands.
- The scorer rejects legacy artifacts without metadata and mismatched training pairs.
  Retraining with `src/scoring/train_affinity_model.py` upgrades legacy artifacts.
- `ad_tanimoto` remains similarity to all 725 known ligands for novelty comparisons.
  New `binder_ad_tanimoto` and `potency_ad_tanimoto` use the respective model references.
  `in_domain` requires both unrounded similarities to be >= 0.30.
- Ten GA, analogue-design, genus-enumeration, and retrosynthesis-preparation entry
  points now require `in_domain`, retaining their existing novelty/property thresholds.
- Invalid and empty scoring inputs retain a stable output schema with boolean gates.
- Model references are loaded from the artifacts, so refreshing the ligand CSV alone
  cannot silently change the applicability domain of an already trained model.

## MD changes

- An explicit `--work-dir` must be new. With no argument, the runner creates a unique
  directory beneath `/content/md_runs`. Each campaign has a unique parent and one work
  directory per seed; repeat campaigns preserve previous files.
- Poses, topology, trajectories, and full docking logs remain in each seed directory.
  GNINA runs without a shell pipeline; nonzero status, stale output, missing/empty SDF,
  invalid pose, and embedding failure stop the run.
- The barostat now also receives the explicit seed. This improves provenance but does
  not assert bitwise cross-platform reproducibility.
- `--run-kind smoke` distinguishes infrastructure checks from candidate pilots.
  Summary parsing excludes smoke, multiple result blocks, incomplete records, and
  nonfinite/negative metrics. Recursive `--log-dir` supports downloaded campaign trees
  and records relative source paths.
- Duration and seed arguments are checked before starting external tools. The campaign
  and smoke drivers require complete result markers as well as successful exit status.

## Verification commands and results

Interpreter used below:
`/usr/local/Caskroom/miniforge/base/envs/lumen/bin/python`.
The shorthand `python` assumes activation of that environment.

```bash
python -B -m unittest discover -s tests -v
```

PASS: 6 tests cover distinct persisted model domains, mismatched/legacy models, stable
empty/invalid scoring schemas, stale/failed/missing docking output, directory collision,
repeated campaign artifact preservation, invalid duration/seed, and invalid/smoke logs.
Campaign and docking execution are mocked; these tests do not validate GPU science.

The revised trainer was run against the existing cached data, with output redirected
to a staging model directory, using:

```python
import importlib.util
from pathlib import Path
p = Path('src/scoring/train_affinity_model.py')
spec = importlib.util.spec_from_file_location('train', p)
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)
m.MODELS = Path('results/validation/2026-09-09-upgrade/models').resolve()
m.MODELS.mkdir(parents=True, exist_ok=True)
raise SystemExit(m.main())
```

Training results: classifier CV ROC-AUC 0.988 (existing unshuffled stratified split,
printed by the trainer as random-split), scaffold ROC-AUC 0.992, external ROC-AUC 1.000.
The external test remains easy: median active/decoy similarity 0.75/0.21. Regressor
scaffold Spearman 0.749, R² 0.570, MAE 0.67. These reproduce the September 3 baseline;
they do not establish a new scientific performance improvement.

```bash
python -B tests/verify_model_upgrade.py models \
  results/validation/2026-09-09-upgrade/models \
  results/validation/2026-09-09-upgrade
python -B src/md/summarize_md_logs.py \
  results/validation/2026-09-09-upgrade/md_runs_clean.csv
git diff --check
```

Model comparison PASS: 731 molecules (725 known + 6 cycle-2 candidates); maximum
classifier probability change 0.0, regressor change 2.665e-15, below the 1e-10 gate.
No formerly out-of-domain molecule became in-domain. Domain count changed 731 -> 730.
The cycle-2 3-Cl aryloxy candidate
`O=S(=O)(c1cccc(Cl)c1)N1CCC[C@@H](Oc2ccc(F)c(F)c2)C1`
has known/binder similarity 0.330 but potency similarity 0.297, so it now fails the
domain gate. Five of six cycle-2 candidates remain in-domain; this is a triage change,
not evidence that the excluded molecule does not bind.

Legacy MD reconstruction PASS: 6 complete records; `r2_md_setup.log` and
`r2v2_md_run.log` excluded as before. Historical summary files were not overwritten.
Python AST parsing PASS for all 53 source/test files. Diff whitespace check PASS.

## Artifact adoption

After verification, the previous model pair was copied to
`results/validation/2026-09-09-upgrade/previous_models/`. Staged and installed SHA-256
values were checked against `verification.json` before replacement. Each staged model
was copied to a `.joblib.tmp` sibling and renamed into the canonical `models/` path.
The shared training ID guards against reading an interrupted mixed pair.

| Artifact | Previous SHA-256 | Adopted SHA-256 |
|---|---|---|
| Classifier | e0bce5933d6688f6efb5f29845fcfff7c6962af2d05c014e88ff5d834dbc7bc0 | 8ab7c917bca1989b457354cd70e9d24cdc0e7fb64e571753510b568a93bd6854 |
| Regressor | 0f35b33b68cfd8041524375af069c9c932722c558ca09d2cfe5314f398001f68 | b8c791e010024e5d83e54a63c087383a01781963950c0bf3bf01f7ee208526fe |

Installed CLI smoke command:

```bash
python -B src/scoring/score_molecules.py results/phase2b/nextgen2_candidates.csv \
  > results/validation/2026-09-09-upgrade/installed_scores.csv
```

Generated models, backups, and verification outputs remain gitignored. Saved historical
candidate tables require explicit rescoring before use with the new gates.

## Remaining gate

The updated MD protocol needs an actual Colab smoke run, including the seeded barostat
and context reinitialization, before a replicated pilot. Setup creates the environment;
`colab_md.py` still must be placed at `/content/colab_md.py` separately. No new MD result,
affinity, selectivity, efficacy, or safety claim follows from this engineering upgrade.
