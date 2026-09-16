# Current session state

Updated: 2026-09-15 (benchmark-v2 evaluation in progress). Master roadmap: `docs/ROADMAP.md` (v3, single source of truth).
Governing method (Layer 2): `DEVELOPMENT_STRATEGY.md`. Forward plan: `docs/MEGAPLAN.md`.
Pre-2026-09-13 session layers: `research-log/2026-09-12-session-state-archive.md`.

## NOW

- **Benchmark-v2 COMPLETE — CONTROL GATE FAILED (2026-09-16).** All 13/13
  batches verified and exported to
  `results/validation/2026-09-15-benchmark-v2/gpu_evidence/`
  (evidence.csv 60 rows, decision.json, manifest.json); T4 session released,
  no supervisor running.
  **GNINA AUC 0.55375 (95% CI 0.406–0.699) vs gate 0.70 → FAIL**; best
  oriented descriptor 0.54375, paired-bootstrap advantage +0.010
  [−0.159, +0.149] → no incremental signal. The historical 0.76875 AUC is
  now confirmed as largely a property-imbalance artifact; on matched
  controls GNINA does not separate known actives from presumed decoys
  (top decoy 7.42 > top active 7.27).
  `next_step = review_scoring_limitations_before_design` — candidate ranking
  and generation stay blocked until alternative ranking evidence exists.
  Details: `research-log/2026-09-15-benchmark-v2-evaluation.md`.
- **Benchmark-v3 FROZEN, NOT YET RUN (2026-09-16).** Answers the question
  v2 could not: does CNNaffinity rank *measured* potency? Design: 20 reused
  verified actives + 120 new stratified ChEMBL binding-potency molecules
  (Ki/Kd/IC50, median pChEMBL, 5 bins × 24, seed 20260916) = 140 mols,
  29 batches. Predeclared gate: Spearman ρ ≥ 0.30 AND lower 95% bootstrap
  CI > 0. Plan: `results/validation/2026-09-16-benchmark-v3/checkpointed_v1/`,
  plan_id `9502cd7d…`; script `scripts/benchmark_v3_potency.py`.
  Exploratory probe on the 20 reused actives: ρ=0.234 (p=0.32, n=20 —
  underpowered, motivates v3). Log:
  `research-log/2026-09-16-benchmark-v3-potency-ranking.md`.
  **To run:** local SMILES preflight, then
  `scripts/supervise_checkpointed_gpu.py --plan/--campaign
  results/validation/2026-09-16-benchmark-v3/checkpointed_v1 --output
  results/validation/2026-09-16-benchmark-v3/gpu_evidence --session
  lumen-benchmark-v3 --max-allocation-attempts 3`. No supervisor running.
- **Composition PASS:** 10,130 eligible source structures yielded 40 unique
  matched decoys; all five descriptor balance gates pass. MW-only AUC 0.505
  (old 0.82875); max absolute SMD 0.20057. Initial 1,159-structure pool failed
  balance; preserved in `local_pool_v3/`; no thresholds relaxed.
  Code/tests currently 60 PASS. New benchmark GNINA outcome remains pending.

- **Deep analysis completed (2026-09-15):** both campaign checkpoints and route
  reviews revalidated (19/19 + 18/18); 51 unittest checks PASS. Current controls
  have a material descriptor baseline: **MW-only AUC 0.82875 vs GNINA 0.76875**.
  Preserve the existing AUC PASS; broader ranking validation remains unproven.
  Cycle-3/4 contain **36 candidate rows / 33 unique isomeric structures** (3 shared).
  Best route-proposed score gain +0.071632; strict route-proposed gain 0.0.
  Details: `research-log/2026-09-15-project-deep-analysis.md`; artifacts:
  `results/analysis/2026-09-15-deep-audit/`.

- **full_project_passes = 0.** Cycle-3 GPU validation COMPLETE (2026-09-12):
  19/19 batches verified, control AUC **0.76875 ≥0.70 PASS**. Only 1/19 clears
  CNNaffinity ≥7.0 (`D90b7bb152662` 7.104) and it is route not_found; the 4
  route-solved candidates cap at ~6.79 → **LIMITED** outcome. Evidence:
  `results/design/2026-09-09-cycle3/post_gpu_review/`.
- **Cycle-4 GPU campaign COMPLETE (2026-09-15 ~19:30 KST).** 18/18 batches
  verified; control AUC 0.76875 ≥0.70 PASS (identical to cycle-3, same 60
  controls). **0/17 candidates reach CNNaffinity ≥7.0** — campaign best
  C4_bz_34diCl 6.860 (non-strict); best strict C4_bz_3Cl4F 6.788. All 17
  route_solved (4–5 proposed reactions). REF anchors reproduce cycle-3
  within 0.003. `strict_cnn_hits_with_route_proposals = 0` → LIMITED;
  `next_step = review_shortfall_before_next_design`. Evidence:
  `results/design/2026-09-12-cycle4/{gpu_evidence_checkpointed,
  post_gpu_review}`; log `docs/research-log/2026-09-15-cycle4-gpu-complete.md`.
  The supervisor crashed post-completion on missing `evidence_routes_v2`
  (cycle-4 uses a minimal gpu_queue); `summarize_design_evidence.py` patched
  to source gate columns from `uncertainty.csv` and the export was completed
  locally. Session released; no process running.
- **D90b paralog pose comparison FIXED (2026-09-15):** `src/scoring/d90b_paralog_pose.py`
  now passes identity gates on both poses (connectivity True/True on the
  heavy-atom single-bond graph) after three converter-normalization fixes —
  aromaticity cleared before `RemoveHs`, chirality/H-count constraints stripped
  from the SMARTS query, and RMSD computed on skeleton conformers with
  query→skeleton index anchoring. Result: symmetry-aware pose RMSD **6.68 Å**
  — a genuinely different docked pose in FKBP12.6, a selectivity-favorable
  structural signal only (no ΔΔG; counter-screen still decides). Output:
  `results/selectivity/d90b_paralog_pose.csv`; log
  `research-log/2026-09-15-d90b-paralog-pose.md`. The same normalization
  pattern is the fix candidate for the L1–L3 paralog SDF issue below.
- **Cycle-4 local evidence COMPLETE (2026-09-14):** all 17 candidates docked
  locally (smina), Trp59-contacting, farther from calcineurin than GPI-1046,
  17/17 synthesizable_easy, 136/136 of the enumerated ketoamide space
  AiZynth-routable, plus a NEW FKBP12.6 counter-dock (1C9H) — FK506 control
  retains pose (0.78 Å); 6 candidates retain, 14 drift. Also proven: 2FKE's
  deposited ligand IS FK506 (0.11 Å to 1FKF), not L-685,818. Detail:
  `research-log/2026-09-14-cycle4-local-structural-prep.md`.
- **Repo:** campaign work was committed at audit start (`e2a392a`); this audit
  adds research-log / PROJECT_LOG / SESSION_STATE documentation, not yet committed.
  An independently appearing untracked `src/generation/design_ketoamide_cycle5.py`
  was observed during audit; it was neither created, modified nor reviewed here.
  Tests 51 PASS. Devin trailer stripped from the last 20 commits at user request
  (backup branch `backup/pre-devin-strip`).

## Current objective

Benchmark-v2 is COMPLETE and the control gate FAILED (AUC 0.55375 < 0.70;
no advantage over descriptor baselines). The chosen post-failure path is a
potency-ranking benchmark: benchmark-v3 is FROZEN (140 molecules, 29
batches, 5 reused with donor provenance) and ready to run. Next executable
step: local SMILES preflight, then launch the v3 supervisor on a dedicated
T4 session (command in NOW section). Gate is predeclared: Spearman
ρ ≥ 0.30 AND lower 95% CI > 0. Do not advance candidates on GNINA ranking
alone until v3 resolves whether any ranking evidence exists; the >=7.0
currency is not evidence-backed.

Resolved (2026-09-16): L1–L3 paralog SDF connectivity mismatches were
converter representation artifacts (stereo annotations only on the FKBP12
side). `paralog_pose_drift.py` now shares the D90b skeleton-normalization +
`mapped_min_rmsd` machinery; 21/21 pairs pass the skeleton-isomorphism
identity gate and pose RMSDs are symmetry-aware (L1 4.37 / L2 5.32 /
L3 6.87 Å — drifters confirmed; FK506 retains 0.78 Å). Output:
`results/selectivity/paralog_pose_drift.csv`; log
`research-log/2026-09-16-paralog-pose-drift-normalization.md`.

Open audit findings: activity confidence metadata is missing in 819/819
cached rows. Minimal-queue export integration regression coverage
and clean-clone artifact reproducibility remain unverified. The prior deep-audit session used no GPU; the newly authorized benchmark-v2
T4 job above is now active.

## Completed baseline (condensed)

- Scorer map: smina pose-only (enrichment 0.455); RF triage (scaffold AUC 0.993,
  potency ρ 0.749, dual-AD `in_domain`); GNINA adopted (enrichment 0.799, matched
  controls 0.76875); ML selectivity not learnable (ρ≈0) — structural rules only.
- Historical leads: L1–L3 high-affinity (6.95–7.21) but custom-synthesis cores;
  R2 genus routable but 6.70 / MD-marginal. Affinity↔synthesizability trade-off
  is matched-control-validated data, not a hypothesis.
- Retrosynthesis: cycle-3 19/19 searched (4 solved/15 not_found); cycle-4 17/17
  solved. Routes are stock-complete proposals — chemistry review unverified.
- Pending gates (unchanged): replicated MD, BMP/calcineurin/FKBP12.6 biology,
  full ADMET. Missing evidence stays "unknown", never a favorable score.

## Resume procedure

Benchmark-v2 is PAUSED at `allocation_limit_reached` (Google T4 503s), 8/13
verified, `next_batch=controls_035`. To resume: set `allocation_attempts` to 0
in `checkpointed_gpu_v1/supervision/state.json` (or pass a larger
`--max-allocation-attempts`) and rerun the same supervisor command — the plan
lock and checkpoints carry the run forward. Do not relaunch while a supervisor
process is alive (`pgrep -fl supervise_checkpointed`).

Cycle-4 is COMPLETE — no supervisor running, session released, export and
post-GPU review already produced (`gpu_evidence_checkpointed/`,
`post_gpu_review/`). Do not relaunch the supervisor for this plan.

For a future campaign, the same supervised-checkpoint pattern applies:
freeze a plan, launch `scripts/supervise_checkpointed_gpu.py`, and on
`complete` run `scripts/review_completed_campaign.py` (MEGAPLAN Phase 1.5).
Note: `export_evidence` requires `evidence_routes_v2.csv` built by
`scripts/summarize_design_evidence.py` — for minimal-column queues build
`all_candidates.csv` + `uncertainty.csv` first (see the 2026-09-15 log).

Do not run two supervisors (the plan lock prevents it); do not stop the VM
while batches verify. `repair_required` means inspect preserved logs first.
