# MEGAPLAN execution — Phase 0 complete, Phase 1 blocked on T4 capacity (2026-09-13)

## Scope

Deep project analysis → `docs/MEGAPLAN.md` (user-approved scope: full program,
repo cleanup as Phase 0, plan lives in docs/). This log records the execution of
Phase 0 and the Phase-1 launch attempts. No new scientific claims; engineering
and bookkeeping only. full_project_passes remains 0.

## Phase 0 — repo hygiene: COMPLETE

Six weeks of uncommitted work (93 items) committed as traceable work units
against the recorded research logs, after a safety snapshot branch
(`wip/pre-megaplan-snapshot`, deleted post-verification):

| Commit | Unit |
|---|---|
| f074193 | .gitignore: attic/ + models/*.joblib.tmp |
| ef377a3 | Governance layer: AGENTS.md, REALPLAN.md, DEVELOPMENT_STRATEGY.md, SESSION_STATE.md, MEGAPLAN.md, ROADMAP v3, PROJECT_LOG, README |
| 83ff0f1 | Data/model integrity: assay-aware ChEMBL, model provenance/training-id, dual-AD in_domain, anchor builder, MD-log summarizer |
| c58098c | Codebase hardening: 47 files; shared pipeline_io/local_tools; colab_gnina_* regenerated from gnina_runtime; corrected RF pair (max clf shift 0.045) |
| ff027ab | Cycle-3 campaign: 412 structures, uncertainty annotation, 19/19 route search (4 solved) |
| fbda6bd | Checkpointed GPU infrastructure: runner, supervisor, review; 46-test suite |
| d4a7584 | Cycle-4 redesign: 136-cap enumeration, 17/17 routable |
| e4568ae | SESSION_STATE compressed to one screen; history archived verbatim to research-log/2026-09-12-session-state-archive.md |

Cleanup: `co.md`, `codex-session-*.md`, `codexhavetoreadthis.txt`,
`docs/IP_DOSSIER 2.md` (verified strictly older — GNINA/MD results predate it)
moved to gitignored `attic/`. `models/training_metrics.json` committed as
provenance. Verification: `python -m unittest discover -s tests` = 48 PASS,
tree clean.

## Phase 1 — cycle-4 launch attempts and hardening

Pre-flight verified: plan.json hashes match inputs (runtime, source.pdb,
gpu_queue, reference_rescore); 18 frozen batches; no live processes; colab-cli
auth valid (user-side; the 2026-09-12 OAuth failure had already been resolved).

Observed failure sequence and fixes:

1. **412 TooManyAssignments** — foreign session `dv_l6` (another project's
   active audio-generation job; never touched) held the T4 quota. Fix
   (8081393): quota contention is transient; supervisor retries with backoff.
   Test added.
2. **Transient `[?]` assignment** — during dv_l6's endpoint reallocation the
   sessions listing briefly showed an unnamed assignment; the safety stop
   fired correctly but was over-strict for foreign churn. Fix (4c686da):
   retry `[?]` up to 12 sightings; persistent unidentified assignment still
   stops for inspection. Two tests added.
3. **Supervisor deaths = machine reboots** (not code): `last reboot` shows
   restarts at 11:00 and 21:22. nohup processes cannot survive a reboot.
   Fix: launchd LaunchAgent `~/Library/LaunchAgents/ai.lumen.cycle4-supervisor.plist`
   (RunAtLoad + KeepAlive-on-failure, throttle 30s) driving
   `results/design/2026-09-12-cycle4/run_supervisor_guard.sh`, which restores
   the PATH launchd lacks (uv/colab under ~/.local/bin, /usr/local/bin) and
   exits 0 on `complete`/`repair_required` so launchd never relaunches a
   terminal state. Managed, not git-tracked (machine-specific, lives in
   gitignored results/). Unload:
   `launchctl bootout gui/$(id -u)/ai.lumen.cycle4-supervisor`.
4. **Current block (external, unchanged):** dv_l6 ended; zero sessions on the
   account; `assign` still returns **503 Service Unavailable** — Google T4
   supply exhausted. 115+ allocation attempts; supervisor retries ≤300s.

## Verified snapshot at session close

- state.json: `retry_wait`, verified_batches 0, next_batch smoke_000.
- **Supervisor intentionally stopped** (user request): `launchctl bootout`
  completed, zero processes, zero Colab sessions. The plist
  (`~/Library/LaunchAgents/ai.lumen.cycle4-supervisor.plist`) is kept on
  disk but unloaded; re-enable with
  `launchctl bootstrap gui/$(id -u) ~/Library/LaunchAgents/ai.lumen.cycle4-supervisor.plist`.
- `python -m unittest discover -s tests` = **51 PASS**; `git status` clean.
- Plan integrity unchanged (hashes re-verified before launch).

## Next session entry point

0. Relaunch the supervisor (launchd bootstrap above, or the nohup command in
   SESSION_STATE "Resume procedure") — the frozen plan resumes from
   `state.json` automatically.
1. `cat results/design/2026-09-12-cycle4/checkpointed_gpu_v1/supervision/state.json`
   - `running_batches`/`verified_batches` climbing → monitor to 18/18.
   - `complete` → run `scripts/review_completed_campaign.py` (MEGAPLAN 1.5).
   - `repair_required` → read last_error + supervisor_run.log before acting.
   - process dead but state mid-run → `launchctl kickstart
     gui/$(id -u)/ai.lumen.cycle4-supervisor` or relaunch manually.
2. Decision gate per MEGAPLAN Phase 2 (anchors: makeable ceiling 6.79,
   unmakeable best 7.10; success = routable ≥7.0).

## Honest notes

- 503 capacity is outside our control; do not switch GPU type mid-protocol
  (T4 is the frozen, validated configuration).
- Even a successful cycle-4 yields at most 1–2 routable ≥7.0 — the STOP
  criterion (≥3) cannot be met this cycle; outcome-A opens the bounded
  cycle-5 vs Layer-3 user decision, not a STRONG verdict.
