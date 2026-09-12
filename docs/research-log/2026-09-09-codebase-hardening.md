# Codebase hardening — 2026-09-09

## Outcome and scope

The six failure modes in `2026-09-09-code-review.md` were addressed in code, with
additional fixes found while checking their callers. This is a completed local
hardening pass, not a proof that every execution path is defect-free. No new GPU
trajectory, synthesis route, binding measurement, or selectivity result was obtained.
Historical candidate CSVs and negative scientific results remain unchanged.
Final regression suite: **21 tests passed**; `git diff --check` passed.

## Changes and review coverage

| Area | Correction | Validation |
|---|---|---|
| GNINA, all nine Colab jobs | Unique work directories; checked exit/timeout; input/output molecule identity, chirality, finite scores/coordinates and complete batch checks; seed and hashed manifest | Failure injection, molecule mismatch, missing rows, generated-source synchronization |
| Generation → selection | Complete marker/count parsing; failed-gate sidecar invalidates an old shortlist; explicit SMILES columns in consumers | Truncated/duplicated logs, invalid molecules, stale CSV and changed hashes |
| Retrosynthesis | `solved`, `not_found`, `timeout`, `error` are distinct; backend failures have no negative label; bounded persistent-worker reads and cleanup; initializer failures do not endlessly respawn workers | Real child-process protocol mismatch/termination and synthetic backend failures |
| MD | Isolated poses; ligand identity check; unwrapped DCD; periodic contacts computed before coordinate rotation; minimum two frames; strict protocol/step/count/metric validation | Pose mismatch and malformed summaries; six legacy logs retained |
| Local docking | Check child exit and required output; archive old outputs; incomplete benchmarks fail instead of yielding partial AUC | Real Open Babel/smina smoke and stale-output subprocess check |
| Structural interpretation | Removed unconditional efficacy/non-immunosuppression claims; no receptor fallback across coordinate frames; sufficient alignment atoms; heavy-atom contacts exclude H/D | Missing-receptor check, source review/import |
| Data and models | Reject censored/nonfinite assays; deduplicate activity IDs; direct-binding endpoint requirement; molecular-identity holdout and negative deduplication; isolated retraining | Synthetic aggregation, full cached-data retraining and 731-molecule comparison |
| Candidate design | Deterministic fragment ordering/seeding; import-safe entry points; correct 1-methylcyclopentyl attachment and methoxy arm label | Structural SMARTS test and four complete local design runs |
| Reporting | Route-search failures remain unknown; motif matches no longer produce invented ring-position/Markush conclusions; unverified reference SMILES withheld | Source review; status-aware merge |
| Reproducibility | New anchor producer with explicit policy/hash; source builder for standalone GNINA jobs; reusable local integration scripts | 65 anchors generated separately; all 56 source modules imported |

`src/config/gnina_campaigns.json` is the preserved campaign input source;
`scripts/build_gnina_jobs.py` embeds `src/scoring/gnina_runtime.py` in each standalone
Colab script. Edit these sources and regenerate, then run `--check`. HQ campaigns
retain exhaustiveness 8 / 5 poses; standard jobs use 4 / 1. The smoke job now uses
4 / 1 rather than its previous multi-pose setting. Scores from different protocols
must not be treated as interchangeable measurements.

MD protocol version 2 stores `production_steps`, 4 fs timestep and 10 ps report
interval. Legacy RMSD-only logs are explicitly labeled `legacy`; new-format logs
missing the protocol fields are rejected. This preserves old evidence without
claiming it satisfies the new protocol. The coordinate handling follows
[OpenMM's DCDReporter periodic-box option](https://docs.openmm.org/latest/api-python/generated/openmm.app.dcdreporter.DCDReporter.html)
and [MDTraj's coordinate superposition API](https://mdtraj.readthedocs.io/en/stable/api/generated/mdtraj.Trajectory.superpose.html).

## Model validation and adoption

Training used the existing cached ligand, negative and enrichment CSVs, not a new
ChEMBL refresh. Classifier training contains 705 positives and 1,179 negatives after
normalizing molecular identity and removing duplicates. The regressor retains 512
direct Ki/Kd ligands. All 21 removed negative rows were normalized duplicates; none
was a newly detected known-positive/held-out overlap in the current cache. The
random CV now explicitly shuffles with seed 42; comparing this
number directly with the former unshuffled split would be misleading.

| Check | Result |
|---|---:|
| Classifier shuffled stratified CV ROC-AUC | 0.998 |
| Classifier scaffold CV ROC-AUC | 0.993 |
| Held-out enrichment ROC-AUC | 1.000 |
| Held-out / classifier-positive structure overlap | 0 |
| Regressor scaffold Spearman / R² / MAE | 0.749 / 0.570 / 0.67 |
| Maximum classifier probability change, 731 molecules | 0.045 |
| Maximum regressor prediction change, 731 molecules | 3.553e-15 |
| Existing six cycle-2 molecules in both model domains | 5 |

The corrected pair was adopted after these checks. The rationale is removal of
duplicate training weight and stronger identity-based holdout, with stable regression
and scaffold discrimination. This is an engineering/triage adoption, not a claim of
improved biological prediction. The external test remains easy: median similarity
0.75 for actives versus 0.21 for decoys. Random ChEMBL negatives are not confirmed
nonbinders. Applicability-domain membership is a heuristic, not proof of accuracy.

Previous canonical models were backed up to
`results/validation/2026-09-09-hardening/previous_models/`. Adopted SHA-256:

```text
classifier 346c03d194c0f11ce6129202ee033dec1f832977c2ab9a25214cf6fd3e387f12
regressor  ffdfe6103e05e17a3c949cf0a185a39adb8ec95c4a85c171b62e4c26437352c2
```

New design outputs are isolated under the validation directory: nextgen 0,
nextgen2 2, rigidified 18, ketoamide 60 retained rows. Empty selections are valid
negative filter outcomes. Historical six-row cycle-2 data were not overwritten.
The new anchor policy retained 65 molecules; it does not reconstruct or replace
the historical manually selected anchor benchmark.

## Commands and artifacts

Commands were run with Python from `/usr/local/Caskroom/miniforge/base/envs/lumen/bin/`.
Below, `python` means that interpreter. `V` refers to the gitignored validation
directory; use fresh output paths for another integration/smoke run.

```bash
V=results/validation/2026-09-09-hardening
python -m unittest discover -s tests -v
python scripts/build_gnina_jobs.py --check
python src/scoring/train_affinity_model.py --output-dir "$V/models"
python scripts/validate_hardening.py "$V/models" "$V/integration"
python src/data/build_anchor_set.py --output "$V/anchors.csv"
python src/md/summarize_md_logs.py "$V/md_legacy_summary.csv" --log-dir results/md
git diff --check
```

The local docking smoke used the same steps now captured in
`python scripts/validate_local_docking.py NEW_OUTPUT_DIRECTORY`: prepare 1FKF receptor,
convert ethanol, dock with seed 42 and exhaustiveness 8, require a parseable new
output. Result: **-2.3108387 kcal/mol**, an execution check only. Ethanol is not a
positive binding control and this does not overturn the failed historical docking
enrichment benchmark.

Artifacts include `tests.log`, `training.log`, `source_inventory.json`,
`integration/report.json`, `integration/*.csv`, the four design logs/CSV directories,
`local_dock/report.json`, `anchors.manifest.json`, `md_legacy_summary.csv` and
`model_adoption.json`. Source inventory covers syntax and import of all 56 modules;
it does not imply their external runtime dependencies were exercised.

## Remaining verification boundaries

- Real Colab execution of the updated GNINA, DiffSBDD and OpenMM paths remains
  required. A local test suite cannot establish GPU compatibility or trajectory quality.
- The real AiZynth backend was not rerun. A search timeout or budget-limited failure
  is not evidence that a compound cannot be synthesized. Batch search duration still
  depends on backend configuration; the persistent GA worker has an external deadline.
- DiffSBDD records source/checkpoint hashes but does not yet establish deterministic
  output across GPU/library versions. These dependency environments are not fully locked.
- Gate sidecars protect new gated outputs. Legacy CSVs without sidecars remain
  readable for compatibility and require their historical provenance to be checked.
- Cached assay data were not refreshed under the stricter collector in this pass.
  Refreshed data and regenerated enrichment/anchor sets need separate model validation.
- Historical MD and structural hypotheses are not new replicated validation, and no
  compound has gained experimental efficacy, selectivity, or synthesis evidence here.
