# Current session state

Updated: 2026-09-13. Master roadmap: `docs/ROADMAP.md` (v3, single source of truth).
Governing method (Layer 2): `DEVELOPMENT_STRATEGY.md`. Forward plan: `docs/MEGAPLAN.md`.
Pre-2026-09-13 session layers: `research-log/2026-09-12-session-state-archive.md`.

## NOW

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
- **Cycle-4 local evidence COMPLETE (2026-09-14):** all 17 candidates docked
  locally (smina), Trp59-contacting, farther from calcineurin than GPI-1046,
  17/17 synthesizable_easy, 136/136 of the enumerated ketoamide space
  AiZynth-routable, plus a NEW FKBP12.6 counter-dock (1C9H) — FK506 control
  retains pose (0.78 Å); 6 candidates retain, 14 drift. Also proven: 2FKE's
  deposited ligand IS FK506 (0.11 Å to 1FKF), not L-685,818. Detail:
  `research-log/2026-09-14-cycle4-local-structural-prep.md`.
- **Repo:** all work committed; tests 51 PASS. Devin trailer stripped from the
  last 20 commits at user request (backup branch `backup/pre-devin-strip`).

## Current objective

Evidence-driven analog design under validated evaluation. Next executable step:
finish the running cycle-4 control-first GNINA gate once a T4 allocates
(supervisor already live; nothing needed but supply).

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
