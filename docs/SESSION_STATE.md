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
- **Cycle-4 GPU campaign: 10/18 verified, supervisor STOPPED (user request,
  2026-09-14 ~00:45 KST).** 2026-09-14 the campaign allocated a T4, verified
  smoke + controls_000–040 (45/60 controls), then the runtime was reclaimed
  mid-run (proxy DNS failure → repair_required, checkpoints intact). Relaunched
  and resumed correctly at `controls_045`, but T4 re-allocation kept returning
  Google capacity 503s; user chose to stop and resume next session. State
  preserved: `retry_wait` / verified_batches 10 / next_batch `controls_045`,
  provisioned=False (nothing to release). Remaining: 3 control batches + 5
  candidate batches (17 cycle-4 caps + 4 cycle-3 anchors). Success = a
  routable cap at CNNaffinity ≥7.0.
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

The supervisor is STOPPED (user request, 2026-09-14 ~00:45 KST; no process,
no allocated session — provisioned=False, nothing to release). launchd job
stays booted out. To resume once a T4 is obtainable, relaunch:

```bash
nohup /usr/local/Caskroom/miniforge/base/envs/lumen/bin/python \
  scripts/supervise_checkpointed_gpu.py \
  --plan results/design/2026-09-12-cycle4/checkpointed_gpu_v1 \
  --campaign results/design/2026-09-12-cycle4 \
  --output results/design/2026-09-12-cycle4/gpu_evidence_checkpointed \
  --session lumen-cycle4-validation \
  >> results/design/2026-09-12-cycle4/supervisor_run.log 2>&1 &
```

On `complete`: `python scripts/review_completed_campaign.py
results/design/2026-09-12-cycle4 --export
results/design/2026-09-12-cycle4/gpu_evidence_checkpointed --output
results/design/2026-09-12-cycle4/post_gpu_review` (MEGAPLAN Phase 1.5).

Do not run two supervisors (the plan lock prevents it); do not stop the VM
while batches verify. `repair_required` means inspect preserved logs first.
