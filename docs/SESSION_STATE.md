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
- **Cycle-4 prepared, in flight (waiting):** 17/17 routable cap-representatives
  frozen in `results/design/2026-09-12-cycle4/checkpointed_gpu_v1/plan.json`
  (18 batches: smoke 3 + 60 controls + 17 candidates + 4 cycle-3 anchors).
  Success = a routable cap at CNNaffinity ≥7.0. See
  `research-log/2026-09-12-cycle4-tradeoff-redesign.md`.
- **Supervisor STOPPED at session close (2026-09-13, user request):**
  `launchctl bootout` done; no processes, no Colab sessions, state preserved
  at `retry_wait` / verified_batches 0 / next_batch smoke_000 — fully
  resumable. To restart next session:
  `launchctl bootstrap gui/$(id -u) ~/Library/LaunchAgents/ai.lumen.cycle4-supervisor.plist`
  (plist kept on disk; RunAtLoad relaunches the guard). Equivalent manual
  nohup command in "Resume procedure" below.
- **Blocker when stopped = Google-side T4 capacity** — `assign` returned 503
  with zero sessions on the account (115+ attempts). On restart the
  supervisor resumes the same frozen plan automatically.
- **Session closed 2026-09-13; next session start here:** relaunch the
  supervisor (above), then read
  `checkpointed_gpu_v1/supervision/state.json` → `complete` → run
  `review_completed_campaign.py` (MEGAPLAN 1.5); `running_batches` → monitor;
  `repair_required` → read last_error first. Detail:
  `research-log/2026-09-13-megaplan-phase0-phase1.md`.
- **Repo:** all work committed (Phase-0 split + supervisor fixes, 2026-09-13);
  `attic/` (gitignored) holds local session dumps; 51 tests pass.

## Current objective

Evidence-driven analog design under validated evaluation. Next executable step:
cycle-4 control-first GNINA gate once the user re-authorizes colab-cli and GPU.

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

The supervisor is intentionally STOPPED (user request, 2026-09-13). To
relaunch — either re-enable the launchd job or run manually:

```bash
launchctl bootstrap gui/$(id -u) \
  ~/Library/LaunchAgents/ai.lumen.cycle4-supervisor.plist
# or manual equivalent:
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
