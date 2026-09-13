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
- **Cycle-4 prepared, awaiting GPU:** 17/17 routable cap-representatives frozen
  in `results/design/2026-09-12-cycle4/checkpointed_gpu_v1/plan.json` (18 batches:
  smoke 3 + 60 controls + 17 candidates + 4 cycle-3 anchors). Success = a routable
  cap at CNNaffinity ≥7.0 — the first makeable-AND-potent candidate. See
  `research-log/2026-09-12-cycle4-tradeoff-redesign.md`.
- **Cycle-4 supervisor LIVE via launchd (2026-09-13):** two nohup supervisor
  deaths were machine reboots, not code failures. Now managed by
  `~/Library/LaunchAgents/ai.lumen.cycle4-supervisor.plist` (RunAtLoad +
  KeepAlive-on-failure) → `results/design/2026-09-12-cycle4/
  run_supervisor_guard.sh`, which adds launchd-missing PATH and exits
  cleanly on `complete`/`repair_required` so launchd never loops.
  Stop it: `launchctl bootout gui/$(id -u)/ai.lumen.cycle4-supervisor`.
- **Blocker = Google-side T4 capacity** — `dv_l6` ended, zero sessions on
  the account, yet `assign` still returns 503 Service Unavailable (113+
  attempts). Pure supply wait; the agent allocates automatically the
  moment capacity returns, then runs smoke→controls→candidates→export
  →release. Monitor `checkpointed_gpu_v1/supervision/state.json`.
- **Repo:** September backlog committed as work units C1–C6 (2026-09-13);
  `attic/` (gitignored) holds local session dumps and the older IP_DOSSIER dup.
  51 tests pass; supervisor 412-retry + bounded-[?] fixes committed.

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

## Resume procedure (when GPU authorized)

```bash
# 1. user: interactive colab-cli re-auth; verify with `colab sessions`
# 2. confirm no live supervisor/session; inspect supervision/state.json
# 3. launch detached supervisor (allocates T4, retries transient failures,
#    verifies each batch, exports evidence, releases session):
nohup /usr/local/Caskroom/miniforge/base/envs/lumen/bin/python \
  scripts/supervise_checkpointed_gpu.py \
  --plan results/design/2026-09-12-cycle4/checkpointed_gpu_v1 \
  --campaign results/design/2026-09-12-cycle4 \
  --output results/design/2026-09-12-cycle4/gpu_evidence_checkpointed \
  --session lumen-cycle4-validation \
  >> results/design/2026-09-12-cycle4/supervisor_run.log 2>&1 &
# 4. monitor supervision/state.json; on completion run
#    scripts/review_completed_campaign.py (see MEGAPLAN Phase 1.5)
```

Do not start a second supervisor; do not stop the VM while batches verify.
Transient 503/transport failures retry automatically; `repair_required` means
inspect preserved logs first. The old `colabx.sh` manual procedure is archived.
