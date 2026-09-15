# LUMEN

**An honest, reproducible de novo design pipeline for non-immunosuppressive FKBP12
ligands, targeting the BMP/BMPR2 signaling axis in pulmonary arterial hypertension
(PAH).**

Full write-up: [`docs/paper/manuscript_EN.md`](docs/paper/manuscript_EN.md) ([한국어](docs/paper/manuscript_KO.md)) ·
Supplementary data: [`docs/paper/manuscript_SI_EN.md`](docs/paper/manuscript_SI_EN.md) ·
Master numeric record: [`docs/PROJECT_LOG.md`](docs/PROJECT_LOG.md) ·
Blog series (한국어): [velog.io/@eurochoic/series/LUMEN](https://velog.io/@eurochoic/series/LUMEN)

> Candidate molecules reported here are **computational hypotheses for experimental
> testing** — not validated binders or drugs. Every number below traces to a dated
> research log in [`docs/research-log/`](docs/research-log/).

---

## The premise

Loss of BMPR2 signaling drives pulmonary arterial hypertension. Because most disease
BMPR2 variants are loss-of-function (haploinsufficiency), the receptor itself is a poor
direct drug target. Tacrolimus (FK506) activates the same axis through a different node —
FKBP12 — but its calcineurin-mediated immunosuppression motivates separating these effects.
LUMEN explores FKBP12-pocket ligand hypotheses intended to preserve BMP activity
while avoiding calcineurin recruitment; whether they achieve both remains unmeasured. The original proposal targeted BMPR2 directly; that
premise was rejected after literature review (see
[ADR-001](docs/decisions/ADR-001-target-redefinition.md)) and the project pivoted to
FKBP12.

## Current evidence (2026-09-15)

**Full-project passes = 0.** Cycle-3 and cycle-4 have complete, verified GNINA
checkpoints, but no candidate combines the strict property/novelty gate,
CNNaffinity ≥7.0, and an audited stock-complete route proposal.

| Campaign | Candidate records | Highest CNNaffinity | Route proposals | Strict ≥7.0 with a route |
|---|---:|---:|---:|---:|
| Cycle-3 | 19 | 7.104 | 4 | 0 |
| Cycle-4 | 17 | 6.860 | 17 | 0 |

The 36 records represent **33 unique isomeric structures**: three cycle-4 entries
repeat cycle-3 structures. Cycle-4's best strict candidate scores 6.788, exactly the
same as its cycle-3 counterpart. A found route is a proposal requiring chemistry
review; `not_found` means the search found no route within its conditions, not that
the compound cannot be synthesized.

### What the evaluation establishes

| Method | Evidence | Demonstrated scope |
|---|---|---|
| smina | reference redocking RMSD 0.81 Å; historical enrichment AUC 0.455 | pose recovery for the tested reference; weak ranking on that benchmark |
| RF potency model | scaffold-split Spearman 0.749; MAE 0.674 | retrospective direct-binding dataset; model domain checks required |
| GNINA | historical enrichment AUC 0.799; current matched-protocol AUC 0.76875 | tested active/presumed-decoy separation; not quantitative prospective affinity validation |
| Selectivity probe | historical FKBP12–FKBP5 correlation ≈−0.01 | that paired-target model failed; this does not establish FKBP12.6 selectivity |

**Benchmark limitation:** ranking the current 60 controls by molecular weight alone
produces AUC **0.82875**, above GNINA's 0.76875. The existing AUC≥0.70 gate remains
passed, but this property imbalance limits what that pass establishes. A separately
frozen property-matched benchmark is being evaluated; it preserves the historical
results and uses presumed negatives, not experimentally confirmed inactive labels.
See the [audit](docs/research-log/2026-09-15-project-deep-analysis.md) and
[prospective benchmark plan](docs/research-log/2026-09-15-benchmark-v2-plan.md).

### Historical candidate hypotheses

Earlier generation and optimization produced L1–L3 at CNNaffinity 7.21/7.04/6.95
under their historical protocol. Their 1 ns MD runs showed limited drift relative
to the first saved production frame. These observations do not satisfy the current
matched, replicated MD gate or establish binding. Atomic contact analysis supports
structural hypotheses about Trp59; residue contacts and calcineurin distances do
not prove paralog selectivity or non-immunosuppressive activity.

The project preserves negative findings, including training-seed dominance during
optimization and disagreement between RF and GNINA rankings. Within selected
cycle-3/4 candidates, RF–GNINA Spearman correlations are 0.019/0.138. Neither model
provides experimental truth labels for these candidates.

### Remaining gates

| Gate | Current status |
|---|---|
| Matched-protocol GNINA | cycle-3/4 complete; benchmark bias stress test in progress |
| Strict candidate + CNNaffinity≥7 + route proposal | none |
| Matched replicated MD | pending; upgraded GPU protocol requires a real smoke run |
| Synthesis | route proposals available; chemistry, current stock and synthesis unverified |
| BMP function, calcineurin/NFAT, FKBP12.6 | unmeasured |
| Full ADMET | unmeasured |

No compound in this pipeline has been synthesized or assayed. FKBP12 binding,
BMP signaling, calcineurin/NFAT effects and FKBP12.6 selectivity are separate
questions. The [master roadmap](docs/ROADMAP.md) defines the gates and
[current session state](docs/SESSION_STATE.md) identifies the next executable step.

## Repository layout

```
docs/paper/              The manuscript (EN/KO), supplementary data, figures
docs/PROJECT_LOG.md       Master chronological record with exact numbers
docs/ROADMAP.md           Stage-gate plan (G1–G8) and current status
docs/decisions/           ADRs — why the target and major method choices were made
docs/research-log/        Dated, granular logs — one per work unit, including failures
docs/target-dossier-FKBP12.md   Target/pocket/selectivity reference
src/structure/            Structure fetch, pocket & interface analysis
src/data/                 ChEMBL ligand collection
src/scoring/              Docking, ML scorers, GNINA rescoring, selectivity/developability
src/generation/           BRICS baseline, DiffSBDD (GPU), GA optimization
src/md/                   Molecular-dynamics pose-stability pipeline
```

`results/` and `data/` are gitignored (large/regeneratable); provenance for every number
lives in the docs above. The GPU steps (DiffSBDD, GNINA, OpenMM MD) run as self-contained
scripts on transient cloud GPUs — see the Supplementary Methods in the paper for the exact
setup and the engineering issues encountered along the way.

## Pipeline integrity checks

For ongoing development, start with [the adopted strategy](docs/DEVELOPMENT_STRATEGY.md)
and [current session state](docs/SESSION_STATE.md). These distinguish completed
evidence from pending validation and record active Colab jobs and resume commands.

The scoring models now carry their own training-reference SMILES and a shared training
ID. Retrain legacy models with `python src/scoring/train_affinity_model.py` before using
the updated scorer. `ad_tanimoto` retains the known-ligand similarity used for novelty;
`binder_ad_tanimoto` and `potency_ad_tanimoto` describe the individual model domains.
`in_domain` requires both to reach 0.30. GA and analogue-selection gates use this flag.
Existing scored CSVs are historical snapshots and are not automatically refreshed.

Run local integrity checks in the `lumen` environment:

```bash
python -m unittest discover -s tests -v
```

On Colab, prepare the MD environment with `src/md/colab_md_setup.py` and place
`src/md/colab_md.py` at `/content/colab_md.py`. Run the smoke driver before the campaign
driver. Each campaign creates a unique directory beneath `/content/md_campaign`, with
separate per-seed poses, trajectories, topology, docking logs, and run logs. Download
the entire campaign directory, then summarize it locally:

```bash
python src/md/summarize_md_logs.py results/md/campaign_summary.csv \
  --log-dir results/md/downloaded_campaign
```

Smoke runs, incomplete or ambiguous logs, and nonfinite metrics are excluded. Local
tests exercise orchestration and parsing; the updated GPU protocol still requires a
real Colab smoke run. See [the upgrade log](docs/research-log/2026-09-09-pipeline-integrity-upgrade.md).

For the subsequent hardening pass, see the
[codebase validation report](docs/research-log/2026-09-09-codebase-hardening.md).
All nine standalone GNINA jobs are generated from a shared runtime and campaign JSON:

```bash
python scripts/build_gnina_jobs.py --check
python scripts/validate_local_docking.py results/validation/new_docking_smoke
python src/data/build_anchor_set.py --output results/validation/new_anchors.csv
```

Generation logs must contain one complete, count-consistent result block. New gated
shortlists carry a hash/status sidecar so a failed retry cannot silently reuse an old
CSV. Retrosynthesis errors/timeouts are unknown outcomes, separate from `not_found`.
New MD summaries require protocol version 2, consistent step/frame counts and metrics.
The adopted classifier removes normalized duplicate negatives; previously saved
candidate tables remain historical snapshots and may differ from fresh selections.

## License / status

Private research project by [@d1pengh4](https://github.com/d1pengh4). Not affiliated with
any institution. Contact: eurochoic@gmail.com.
