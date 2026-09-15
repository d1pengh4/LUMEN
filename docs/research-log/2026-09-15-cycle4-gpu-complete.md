# 2026-09-15 — Cycle-4 GPU campaign complete: control gate PASS, affinity ceiling 6.86 < 7.0

## Execution summary

- T4 capacity returned ~18:19 KST; supervisor relaunched and resumed at
  `controls_045` from preserved checkpoints (10/18 verified carried over).
- Remaining 8 batches completed on a single T4 session
  (`lumen-cycle4-validation`, attempt `supervised-9b5641484b16`):
  controls_045/050/055 + candidates_000/005/010/015/020.
- **18/18 batches CHECKPOINT_VERIFIED.** Session released; no dangling runtime.
- Supervisor then crashed in `export_evidence`: `evidence_routes_v2.csv` /
  `uncertainty.csv` had never been built for cycle-4, and its `gpu_queue.csv`
  is a minimal 5-column queue (cycle-3's queue embeds the full scored table).
- Reconstruction performed locally, no GPU needed:
  - `all_candidates.csv` via `iterative_design.annotate` on the 17-queue set.
  - `uncertainty.csv` via `src/scoring/annotate_uncertainty.py`.
  - `evidence_routes_v2.csv` + manifest via `summarize_design_evidence.py`
    (patched: when the queue lacks gate/evidence columns, pull them from
    `uncertainty.csv` with explicit bool/float casting — backward compatible;
    cycle-3 path unchanged).
  - `export_evidence` + `review_completed_campaign` rerun; review patched to
    accept `retrosynthesis/` (cycle-4 layout) in addition to
    `retrosynthesis_resume/` (cycle-3), and to report the actual candidate
    count in `pareto_scope`.

## Control gate

- **control_auc = 0.76875 ≥ 0.70 → PASS** — identical to cycle-3 (same 60
  matched controls, same exhaustiveness=8/num_modes=5 protocol, deterministic
  GNINA scoring).
- Cross-run reproducibility of the 4 cycle-3 reference anchors is excellent:

| anchor | cycle-3 | cycle-4 rerun |
|---|---|---|
| REF_D90b_710_nomake | 7.104 | 7.1037 |
| REF_D04_679 | ~6.79 | 6.788 |
| REF_De3_673 | ~6.73 | 6.729 |
| REF_D07_657 | ~6.57 | 6.571 |

## Candidate results (17 cycle-4 caps, all route_solved)

| candidate_id | CNNaffinity | strict_pass | note |
|---|---|---|---|
| C4_bz_34diCl | 6.860 | no (logp;novelty) | campaign best |
| C4_py2 | 6.826 | no (novelty) | |
| C4_bz_3Cl4F | 6.788 | **yes** | best strict |
| C4_py_6Cl_3 | 6.787 | **yes** | |
| C4_bz_4Cl | 6.771 | no (novelty) | |
| C4_py_5F_3 | 6.769 | **yes** | |
| C4_bz_34diF | 6.737 | no (novelty) | |
| C4_py_6CN_3 | 6.729 | **yes** | |
| C4_py3 | 6.697 | no (novelty) | |
| C4_py_2F_3 | 6.694 | **yes** | |
| C4_py_6F_3 | 6.683 | no (novelty) | |
| C4_bz_4CF3 | 6.660 | no (novelty) | |
| C4_py_5CN_2 | 6.571 | **yes** | |
| C4_py4 | 6.537 | no (novelty) | |
| C4_bz_4CN | 6.530 | no (novelty) | |
| C4_bz_3CN | 6.391 | no (novelty) | |
| C4_bz_4F | 6.296 | no (novelty) | |

- `strict_cnn_target_passes = 0`; `strict_cnn_hits_with_route_proposals = 0`;
  `full_project_passes = 0`.
- Decision: `next_step = review_shortfall_before_next_design`.
- Review artifacts: `post_gpu_review/{review.json, candidate_review.csv,
  provenance.json}`; export: `gpu_evidence_checkpointed/{evidence.csv,
  decision.json, scores_with_references.csv, manifest.json}`.

## Scientific interpretation

- The affinity↔synthesizability trade-off is now **quantitatively bounded in
  both directions**: every one of the 136 enumerated ketoamide variants is
  AiZynth-routable, and the 17 representative caps measured by validated GNINA
  span 6.296–6.860 — a ceiling ~0.24 log below the unroutable parent D90b
  (7.104). Making the chemotype routable did not recover ≥7.0 affinity.
- 11/17 caps fail strict novelty (ad_tanimoto ≥0.40) — expected for a bounded
  analog enumeration around a known scaffold; the gate is working as designed.
- Combined with cycle-3: across 36 GPU-scored designs the only ≥7.0 structure
  remains the non-synthesizable D90b. Within this scaffold class, CNNaffinity
  ≥7.0 appears coupled to the D90b cap context that also defeats the route
  search.
- Still unassessed (unchanged, honestly recorded): BMP function,
  calcineurin/NFAT, FKBP12.6 selectivity (counter-dock ranker only), full
  ADMET, replicated MD.

## Next-step options (not yet executed)

1. Cycle-5 design: move affinity via the acyl/ring context or a different
   privileged motif rather than the exhausted cap axis.
2. Alternatively accept LIMITED twice and prioritize the methodology paper:
   control-gated checkpointed GNINA, fast-ML/GNINA decorrelation, quantified
   affinity↔synthesizability trade-off, FKBP12.6 counter-dock ranker.
