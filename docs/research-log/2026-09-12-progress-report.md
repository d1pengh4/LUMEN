# Progress report — current verified snapshot

## Objective

Develop reproducible FKBP12 candidate hypotheses for the BMP/PAH program while
keeping binding predictions, BMP function, calcineurin/NFAT risk and FKBP12.6
selectivity separate. Computational filters do not establish therapeutic efficacy.

## Completed artifacts

| Work | Verified result |
|---|---|
| Bounded cycle-3 generation | 412 unique structures; 10 strict local-filter passes; 19 queued (7 strict, 12 exploratory) |
| Historical overlap | 351 absent from scanned phase2b CSVs; not a public novelty/patent finding |
| Uncertainty/risk annotation | 412 annotated with model-domain/tree-disagreement information and explicit biological unknowns |
| Route queries | All 19 searched: 4 solved proposals, 15 not_found within the configured budget |
| Route audit | Each solved candidate has one stock-complete four-reaction proposal; chemistry and current purchasing availability remain unverified |
| GPU controls | All 60 verified; tie-aware AUC 0.76875 passes prospective 0.70 threshold |
| Candidate/reference GPU evaluation | **10/29 verified and locally stored**; batch `candidates_010` running |
| Software checks | Latest full suite 46 tests passed; generated standalone jobs synchronized |

## Engineering changes

Preserved original route results; implemented atomic route checkpoints and evidence
integration. Added frozen GPU plans, per-batch downloads, hash/identity/protocol
validation, attempt isolation and detached retry supervision. Fixed unspecified
stereo and explicit-hydrogen representation handling without allowing specified
stereo inversion, isotope changes or connectivity changes. Raw failed archives and
locally derived parser-recovery provenance are retained.

The supervisor survived repeated Colab assignment 503s, later allocated T4 and
advanced the actual computation. Earlier parser errors were investigated before
recovery; incomplete or corrupted outputs were not counted as passed gates.

## Active execution and next decision

Dedicated session: `lumen-checkpoint-validation-r2`; attempt:
`supervised-e57ce1b5a4ec`; supervisor PID **17838**, confirmed live. Runner log was
updated 25 seconds before this snapshot. The scientific progress is taken from
verified checkpoint directories; supervisor fields from launch time can lag.

Remaining at this snapshot: **19 of the 29 candidate/reference entries**. Preserve
all results, then export joined evidence/decision and release the dedicated VM.
Compare GNINA results alongside strict properties, uncertainty and proposed routes;
do not nominate a final lead from this incomplete batch.

BMP function, calcineurin/NFAT effects, FKBP12.6 selectivity, full ADMET and matched
replicated MD are still pending for this candidate set. Macrocycle reference-guided
generation, receptor-ensemble validation and FEP are staged work, not completed
capabilities or established evidence. Full-project passes remain zero.

Artifacts under `results/design/2026-09-09-cycle3/`:
- `all_candidates.csv`, `lineage.csv`, `gpu_queue.csv`, `uncertainty.csv`.
- `retrosynthesis_resume/route_audit.json`, `evidence_routes_v2.csv`.
- `checkpointed_gpu_v1/control_gate_verified.json`, `checkpoints/`, `tests_46.log`.
- Live `checkpointed_gpu_v1/supervision/state.json` and attempt runner logs.
- Final `gpu_evidence_checkpointed/` is not yet created at this snapshot.
