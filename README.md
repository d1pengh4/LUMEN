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

## Current status (2026-12-17) — LIMITED/plateau; this is now a methodology paper

**Full-project passes = 0, confirmed across three independent design cycles.** The
project's own pre-registered decision gate routes this outcome to a methodology
paper rather than further generation cycles — that paper is now finished; see the
[full write-up](docs/paper/manuscript_EN.md) for the complete, current account.
The summary below is a pointer, not a replacement for it.

**A benchmark confound we found and corrected in our own methodology.** The GNINA
affinity-ranking validation originally reported here (enrichment AUC 0.799) turned
out, on property-matched controls, to be substantially a molecular-weight artifact
(matched AUC 0.554 — **FAIL** against the 0.70 gate). A redesigned benchmark against
140 molecules with directly measured potency restored a smaller, real ranking signal
(Spearman ρ = 0.512, 95% CI [0.373, 0.629] — **PASS**), weaker than the ligand-based
RF ranker (ρ = 0.736) and now used only as an orthogonal, structure-based
cross-check.

**Three independent generation cycles reproduce the same trade-off.** The original
BRICS/DiffSBDD-GA leads (L1–L3, CNNaffinity 6.95–7.21); a retrosynthesis-in-the-loop
screen yielding a routable Markush genus (R2); and a GPU-scale pipecolamide/
α-ketoamide campaign yielding the lead **D06** (CNNaffinity 6.77, 4-step confirmed
catalog route) — in every cycle, the one chemotype that is replicated-MD-stable
(L1) is not catalog-synthesizable, while every catalog-routable chemotype is only
MD-marginal, never stable.

**A newly identified, stereospecific selectivity handle.** FKBP12 and the
arrhythmia-relevant paralog FKBP12.6 differ at only two pocket residues (Trp59,
Ile90). Every lead reaches Trp59; a new substituent on D06's pipecolamide ring (C4)
is the first to also reach Ile90 — stereospecifically, with independent GNINA
support — though this candidate's own molecular-dynamics stability is only
partially confirmed (2 of 3 replicate seeds) and remains an open hypothesis.

**Intellectual property: filed, then abandoned after a self-run prior-art check.**
A Korean provisional patent application was filed on the D06 chemotype
(10-2026-0186259, 2026-09-29). A prior-art search run while preparing the paper —
never done at filing time — found the core pharmacophore closely matches 1990s-era
FKBP-ligand patent families. In light of that, the author decided not to convert
the provisional or seek patent protection on any compound in this program,
including the Ile90 analogs, and published the manuscript and this repository in
full on that basis. See §3 of the paper for the complete reasoning.

No compound in this program has been synthesized or assayed. The decisive next
step is wet-lab validation (FKBP12 binding, calcineurin/NFAT, FKBP12.6
counter-screen), not further computation — see the paper's experimental roadmap.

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

Independent research project by Euro Choi ([@d1pengh4](https://github.com/d1pengh4)),
Hwasan Middle School, Jeonbuk, South Korea. Not affiliated with any institution.
Published in full, including code, data provenance, and a prior patent filing that was
not pursued after a self-run prior-art check (see the paper's IP note). Contact:
eurochoic@gmail.com.
