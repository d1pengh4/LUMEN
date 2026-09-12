# Deep research and benchmark hardening (2026-09-03)

## Objective

Reassess the biological and computational evidence behind a non-immunosuppressive
FKBP12 ligand for PAH, then apply the highest-confidence findings to the benchmark and
training-data pipeline. Compute assumption changed from free-tier/frugal T4 to **Colab
Pro**, enabling replicated MD and free-energy work in later gates.

## Literature findings

- Low-dose FK506 has direct preclinical support for releasing FKBP12 from ALK1/2/3 and
  restoring BMP signaling, but the 23-patient phase IIa study established tolerability,
  not clinical efficacy.
- GPI-1046 binding is assay-dependent. A 2023 head-to-head TR-FRET study reproduced
  strong binding for Q-2361/L-685,818 (~2 nM), while GPI-1046 competed only partially at
  10 µM. Therefore Q-2361/PDB **2FKE** is the stronger non-immunosuppressive affinity
  benchmark; GPI-1046 remains a mechanism/template control.
- Follow-up identity audit found a deposition caveat: 1FKF and 2FKE both contain the
  `FK5` component with formula C44H69NO12, although 2FKE's title/citation identify
  L-685,818 and the literature specifies C18-OH/C21-ethyl substitutions. Therefore 2FKE
  is accepted as structural context only; its ligand must be chemically rebuilt and
  checked before docking/FEP calibration.
- Small changes on the solvent-exposed face of an FKBP12-bound ligand can control
  calcineurin recruitment. Static distance to the 40s loop is insufficient by itself.
- FKBP12.6 also binds ALK2 in a structurally conserved complex. Avoiding FKBP12.6 may
  improve RyR2 safety but could alter BMP efficacy; this is an unresolved functional
  trade-off, not a proven one-directional selectivity benefit.
- On-mechanism counter-screens should include hepcidin, Activin A/ALK2, SMAD2/3, and
  cardiac Ca handling in addition to NFAT/calcineurin.

Full citations, disagreements, and recommendations: `report-source.md`.

## Code changes

1. `src/structure/fetch_structures.py`: added 2FKE as the Q-2361/L-685,818 benchmark.
2. `src/config/targets.py`: added `benchmark_complexes=("1FKF", "1F40", "2FKE")`.
3. `src/data/collect_chembl_ligands.py`:
   - preserves an assay-level `fkbp12_activities.csv`;
   - records endpoint and assay metadata;
   - prefers direct Ki/Kd records;
   - aggregates repeat measurements by median and retains standard deviation/count,
     replacing the prior optimistic maximum-value deduplication.
4. `src/scoring/train_affinity_model.py`: trains the potency regressor on direct Ki/Kd
   ligands when at least 100 are available, with an explicit fallback warning.

## Verification

Commands:

```bash
/usr/local/Caskroom/miniforge/base/envs/lumen/bin/python -m compileall -q \
  src/data/collect_chembl_ligands.py src/structure/fetch_structures.py \
  src/config/targets.py src/scoring/train_affinity_model.py
/usr/local/Caskroom/miniforge/base/envs/lumen/bin/python src/structure/fetch_structures.py
git diff --check -- src/structure/fetch_structures.py src/config/targets.py \
  src/data/collect_chembl_ligands.py src/scoring/train_affinity_model.py
```

Results: syntax/diff checks passed. A synthetic aggregation check confirmed that Ki
values 6.0 and 8.0 aggregate to median 7.0 and exclude a same-molecule EC50 of 9.0.
Structure fetch passed for all six entries; 2FKE downloaded at 114,534 bytes with 960
ATOM/HETATM records. The first validation attempt using `python` failed because that
command is absent from PATH; rerunning with the explicit `lumen` interpreter passed.

## Live ChEMBL refresh and model gate

The pre-change dataset and models were preserved under a temporary baseline directory.
Baseline SHA-256 values were:

- ligands: `9650ae328abd289a51463cc61a823a30f3f64ca6cb5051f2c2fc3dfc10a1b3ac`
- classifier: `e27bd09cc404ba25d2cc5b9d143a6b1ef4fb1a8b6b48b5a3cf0c5f451986f1b8`
- regressor: `cdfff654ec41c18cb23ac770e486419c1012468439d4af9c363ce4f9138606f1`

`collect_chembl_ligands.py` then returned 821 raw records and retained 819 assay records,
725 unique ligands, and 512 ligands with direct Ki/Kd measurements. Endpoint counts were
Ki 392, Kd 163, IC50 222, and EC50 42. Median pChEMBL was 6.70; maximum fell from the
optimistic 11.0 to 10.52 after median aggregation.

Retraining results:

| metric | prior | assay-aware model | assessment |
|---|---:|---:|---|
| classifier random ROC-AUC | 0.987 | 0.988 | stable |
| classifier scaffold ROC-AUC | 0.993 | 0.992 | stable |
| easy external ROC-AUC | 1.000 | 1.000 | unchanged; not decisive |
| regressor scaffold Spearman | 0.748 | 0.749 | stable |
| regressor R² | 0.56 | 0.570 | stable |
| regressor MAE | ~0.66 | 0.67 | stable |

On the six cycle-2 candidates, old-vs-new pChEMBL rank Spearman was 0.943 and the largest
absolute score change was 0.19. One local rank swap occurred between the 4-OMe aryloxy and
3,5-diCl aryloxy candidates. This is below the model MAE and does not constitute a potency
claim. The assay-aware model passes the replacement gate because rigor improved without a
material loss of validated performance.

New artifact SHA-256 values:

- ligands: `9b5ff1e2e428cfb7bfb24262a7247129525a106ddb5586cd431948ae7c9710c5`
- assay-level activities: `9ad243770f3a2ae91d0955d61141f53d8bd91c348c44235f3b755bc844b58653`
- classifier: `e0bce5933d6688f6efb5f29845fcfff7c6962af2d05c014e88ff5d834dbc7bc0`
- regressor: `0f35b33b68cfd8041524375af069c9c932722c558ca09d2cfe5314f398001f68`

## MD provenance repair

The malformed `g3_md_rmsd.csv` was not edited. Added `src/md/summarize_md_logs.py`, which
accepts only complete `MD_RESULT_BEGIN/END` blocks and emits a fixed-schema
`results/md/md_runs_clean.csv` with its source log recorded per row. Six runs were
recovered: L1, L2, L3, S1, R2, and aryl_CC. `r2_md_setup.log` and
`r2v2_md_run.log` were explicitly skipped as incomplete; the latter contains no raw RMSD
marker, so its previously reported numeric result is not independently recoverable from
the stored log and must not be treated as provenance-complete.

## Current limitations and next gate

The revised model remains a chemical-similarity potency proxy with MAE 0.67 log unit; its
external classifier test remains artificially easy. It does not predict FKBP12.6,
calcineurin recruitment, BMP efficacy, or safety. The next gate is to build a benchmark
panel around 1FKF, 1F40, and 2FKE and then prepare replicated Colab Pro MD inputs. No
candidate should advance on the revised ML score alone.

## Replicated-MD preparation and paused Colab run

`src/md/colab_md.py` was upgraded for the Colab Pro validation campaign:

- accepts an explicit random seed and passes it to RDKit, GNINA, OpenMM, and velocity
  initialization;
- separates 100 ps NVT and 500 ps NPT equilibration from production;
- fails if GNINA produces no pose;
- reports RMSD both against the original docked pose and production frame 0;
- reports pocket minimum distance and heavy-atom contact counts for residues defined by
  the FKBP12 pocket.

`summarize_md_logs.py` remains backward-compatible with legacy logs and records whether
the RMSD reference is the old production-frame convention or the new docked-pose
convention. Compilation, legacy-log parsing, and `git diff --check` passed locally.

A fresh Colab T4 bootstrap was started with:

```bash
src/generation/colabx.sh run --gpu T4 --timeout 1800 src/md/colab_md_setup.py
```

The command produced no setup marker before the user-requested stopping point and was
terminated with Ctrl-C after approximately 90 seconds. **No Colab environment success and
no new MD result are claimed.** Resume by rerunning the bootstrap to completion, then run
R2-v2 with at least three explicit seeds. The new protocol is not accepted until one
short smoke run verifies OpenMM context reinitialization after adding the barostat.

## Q-2361 identity follow-up

Additional web/PDB checking confirmed a material archive discrepancy: 2FKE is titled and
cited as the L-685,818 complex, while its deposited `FK5` component is the same
C44H69NO12 component used by 1FKF. Literature consistently describes L-685,818 as
C18-hydroxy/C21-ethyl FK506. The manifest and target configuration now carry an explicit
warning. No inferred SMILES or hand-edited structure was created. Exact ligand rebuilding
remains blocked on a traceable stereochemically explicit source or a carefully audited
transformation from FK506.
