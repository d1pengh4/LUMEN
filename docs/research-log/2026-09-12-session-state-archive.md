# SESSION_STATE archive — pre-2026-09-13 historical layers

Archived verbatim from docs/SESSION_STATE.md when the file was compressed to a
one-screen current-state format (MEGAPLAN Phase 0.4). Superseded entries remain
for provenance; the live file carries only what is true now.

---

# Current session state

Updated: 2026-09-12. Master roadmap: `docs/ROADMAP.md` (v3, single source of truth).
Governing method (Layer 2): `DEVELOPMENT_STRATEGY.md`.

> **✅ CAMPAIGN COMPLETE (2026-09-12 13:53):** All 19 batches verified; GPU session
> released (no active sessions). Control AUC **0.76875 PASS**. Candidate GNINA done:
> **only 1/19 clears CNNaffinity ≥7.0** (`D90b7bb152662`, 7.104) — but it is
> **route not_found (not synthesizable)**. The 4 route-solved candidates top out at
> ~6.79 (<7.0). **full_project_passes = 0. Outcome = LIMITED, not STRONG** (STOP
> criterion needed ≥3 developable/novel/synthesizable at ≥7.0). Results:
> `post_gpu_review/{review.json,candidate_review.csv}`.
>
> **DECISION (user 2026-09-12): targeted cycle-4 redesign of the affinity↔synth
> trade-off.** Done GPU-free: (a) fast-ML proven uncorrelated with GNINA for this
> chemotype (D90b pred 5.49→GNINA 7.10; D38 pred 6.05→GNINA 6.39) — GNINA is sole
> affinity arbiter; (b) enumerated 136 ketoamide cap variants; (c) **routability
> screen 17/17 SOLVED** — the high-affinity heteroaryl direction IS makeable.
> `results/design/2026-09-12-cycle4/gnina_queue_cycle4.csv` = 17 routable cap-reps
> READY for the control-first GNINA gate (awaiting user GPU go). See
> `research-log/2026-09-12-cycle4-tradeoff-redesign.md`. full_project_passes still 0.
> Nothing running now (all processes exited clean). The banner below is historical.
>
> ---
> **START HERE (next session):** GPU re-authorized by user ("gpu 진행해봐").
> Old `lumen-checkpoint-validation` session is no longer active. Local input-stereo
> validation repaired; now **smoke 3/3, controls 60/60** verified.
> **Control AUC 0.76875 >=0.70: PASSED.** Candidate/reference evaluation (29 total)
> is running, starting with `candidates_000`. See `control_gate_verified.json`.
> Latest snapshot: **15/29 candidate/reference entries verified**;
> `candidates_015` running. PID 17838 live. Local post-GPU review watcher PID 19000
> waits for completed export, then audits raw routes and creates Pareto comparisons.
> Do not duplicate it. See `research-log/2026-09-12-post-gpu-review-plan.md`. Full report:
> `research-log/2026-09-12-progress-report.md`. Read checkpoints for newer progress.
> Replacement `lumen-checkpoint-validation-r2` is now active after earlier 503s;
> attempt `supervised-e57ce1b5a4ec` is processing candidate batches.
> GPU authorization remains valid.
> USER REQUESTED PERSISTENCE: automatic supervisor **PID 17838** now runs detached,
> retrying transient allocation/transport failures. Do NOT start another allocator
> or runner. Current live state: `checkpointed_gpu_v1/supervision/state.json`;
> log: `checkpointed_gpu_v1/supervisor.log`. It provisions T4, resumes at
> candidate batches, exports terminal evidence and confirms dedicated-session release.
> The first supervisor eventually allocated T4 and advanced the work, then released
> it after a parser failure. Saved raw results were recovered without redocking.
> Read `research-log/2026-09-12-hydrogen-parser-recovery.md` (46 tests passed).
> Read `research-log/2026-09-12-gpu-resume.md`; inspect server/checkpoints before retrying.
> Handoff review:
> `research-log/2026-09-11-claude-handoff-review.md`. The original resume runner had
> destructive restart bookkeeping and omitted evidence integration; repaired.
> Local route continuation completed on 2026-09-11: **19/19 searched, 4 solved,
> 15 not_found, 0 errors**. Audited stock-complete routes match all four solved
> candidates (four reactions each). Current evidence: `evidence_routes_v2.csv`.
> The prior GPU validation was interrupted; there is no complete control result.
> An unrelated Colab session `dv-d1` was listed on 2026-09-11; do not repurpose it.
> NEW: checkpointed GPU runner implemented and tested locally (**41 tests passed**).
> Plan: `results/design/2026-09-09-cycle3/checkpointed_gpu_v1/plan.json`;
> 19 batches, zero GPU results. Read
> `research-log/2026-09-11-checkpointed-gpu-recovery.md` for the new procedure.

## Current objective

Continue the FKBP12/BMP project through evidence-driven analog design and validated
evaluation. User authorized Colab CLI GPU execution and persistent session reporting.

Current milestone: integrate evidence for the 19 selected cycle-3 candidates and
make an explicit next-gate decision. Strict local filter passes do not substitute
for matched control docking, route review, replicated MD or biological evidence.

## Completed baseline

- Codebase hardening: `research-log/2026-09-09-codebase-hardening.md`.
- Cycle-3 two-round local generation finished in `results/design/2026-09-09-cycle3/`.
  412 unique generated structures; 351 absent from the scanned historical phase2b
  CSVs; 10 strict-filter passes; 7 diverse strict and 12 exploratory queue members.
  These are model hypotheses, not full-project passes. Historical-project novelty
  currently scans phase2b CSVs only, not every artifact or public chemical database.
- `round1.csv`, `round2.csv`, `all_candidates.csv`, `lineage.csv`, `manifest.json`,
  reference rescoring and standalone candidate/control GNINA scripts are retained.
- Existing model pair and previous model backups are documented in the hardening log.

## Active work / next steps (updated 2026-09-10 evening)

GPU re-authorized; dedicated T4 is active. Complete control AUC is 0.76875 (pass).
Candidate batches are running. Check process/state before intervention.

1. DONE 2026-09-11: all 15 pending route searches, re-audit, and new
   `evidence_routes_v2.csv` plus source-hash manifest. Original v1 preserved.
   GPU intermediate artifact recovery and attempt isolation are now implemented
   and locally tested. Four route proposals still require chemistry review.
2. Re-launch the control-first GPU validation only when the user re-authorizes a
   new T4. Use `scripts/run_checkpointed_colab.py` and its frozen plan; validate a
   real smoke checkpoint first. The old commands below are historical. Each new
   batch has at most five molecules and its own 3,000-second process deadline.
   Fixed seeds do not guarantee bitwise-identical reruns. Controls are 20 active / 40 presumed decoys.
3. Only after a passed control AUC gate: join real GNINA scores into evidence_v2 and
   record the next-gate decision. Full-project passes remain zero.

## STATUS 2026-09-10 evening — GPU validation session LOST (supersedes live-progress bullets below)

- The control-first GPU job reached **37/60 control docks** (smoke 3/3), then the
  Colab T4 runtime was reclaimed ~19:37 (kernel HTTP 404 despite a valid token;
  keep-alive died; `lumen-cycle3-validation` dropped from sessions.json). VM
  `gpu-t4-s-kkb-ass1c1-b19pw3iob4w9` shows `[?]` server-side, unreachable by name/id.
- Partial control docks were not recovered. **No candidate results were lost** (they
  run only after the 60-control AUC gate, which never completed). Controls are
  fixed-seed, but exact reproduction is unverified. All local artifacts intact.
  Reclamation was the prior session's diagnosis; provider-side causality is not
  established by a kernel 404 and missing local session mapping alone.
- Fixed `scripts/watch_colab_validation.py` (transient `TimeoutExpired` no longer
  crashes the supervisor; `mkdir(exist_ok=True)` allows restart). Stopped the
  orphaned `complete_colab_campaign.py` and the local waiter.
- Full detail + exact resume commands: `docs/research-log/2026-09-10-evidence-driven-development.md`
  ("Addendum" section). `scripts/*` are untracked git working files.

## This session's continuation (HISTORICAL — the live-progress bullets below predate the GPU loss above)

- Added `src/scoring/annotate_uncertainty.py`; all 412 structures now have tree
  disagreement, BRENK warnings and explicit unassessed BMP/selectivity/ADMET fields
  in `results/design/2026-09-09-cycle3/uncertainty.csv`. No calibrated binding
  probability, biological penalty or new active-learning label was invented.
- Colab CLI authentication/listing worked. No existing sessions. Two attempts at
  `lumen-cycle3-validation --gpu T4` failed with POST assignment HTTP 503
  Service Unavailable. No GPU result or allocated session was obtained.
- UPDATE 2026-09-10: a third attempt succeeded. Session `lumen-cycle3-validation`
  is allocated for the prepared control-first GPU job. Inspect this session before
  allocating anything else; download results and stop it when finished.
- Real retrosynthesis completed: aspirin control solved (1 step); candidates
  D04de432f1ced, De3f21a808b86, D07eb9cd0e7bb reported solved (4 steps each),
  Df522e1f08f1c not_found. Fifteen queue members remain untested. Configured
  30-second search limits were not hard wall-clock limits: two queries took
  229.92 and 187.29 seconds. Preserve this timing caveat.
- `evidence_v1.csv` joins all 19 identities with uncertainty and route status.
  Full project passes remain zero; chemistry review and GPU gates are pending.
- Detached GPU supervisor PID 4181. Smoke completed: active1 6.772, active2 6.004,
  aspirin 4.512. The 60-molecule control gate is running; no AUC verdict yet.
- A local watcher is active: `scripts/watch_colab_validation.py --session
  lumen-cycle3-validation --output results/design/2026-09-09-cycle3/gpu_download`.
  Watch log: `/tmp/lumen-cycle3-watch.log`; durable progress: `gpu_download/state.json`.
  It downloads completed/failed run logs and archive, then stops this session.
  Do not start a second watcher or stop the VM before downloads. On polling/download
  failure, inspect its log and recover manually; do not assume the session was released.
- After watcher completion, inspect `gpu_download/state.json`, `exit.json` and
  `gpu_results.tar.gz`. Extract to a NEW directory, validate control/candidate
  completeness and provenance, join actual scores into a new evidence version,
  then record the next-gate decision. Current milestone/goal remains active.
  Automatic local completion is also running via `scripts/complete_colab_campaign.py`;
  status is in `results/design/2026-09-09-cycle3/completion.json`, log in
  `/tmp/lumen-cycle3-completion.log`. It invokes the finalizer after download/release.
  Do NOT invoke the finalizer concurrently. On failure, inspect `finalization.log`
  and recover without overwriting partial evidence. The finalizer rechecks score JSON
  against actual SDF, input hashes and frozen identities.
- Last progress snapshot: smoke 3/3 and control result headers 12/60. No final AUC
  verdict or candidate ranking yet. Read watcher state for the current count.
- Continuation validation: **30 tests passed**. Downloaded score values are checked
  against actual SDF properties, and control/candidate receptor, binary and preparation
  must match. Evidence v2 will also include audited complete-route counts and reaction
  review flags, keeping untested routes distinct from zero complete routes.
- `measured_neighbors.csv` maps each queue member to three direct Ki/Kd reference
  ligands (57 records) with the exact training-source hash; it does not transfer
  those measured activities to the generated compounds.
- Local preparation found MMFF 200 iterations insufficient for the first controls.
  Increased the maximum to 2,000 while retaining mandatory convergence, recorded
  in manifests. Exact smoke/control/candidate batches passed preparation: 3/60/29.
  The 29 include 19 queue molecules and all 10 rows of the historical FINAL_leads
  table (first three are L1–L3). Preparation is not docking validation.
- Current generated GPU entry point is `results/design/2026-09-09-cycle3/colab_validation.py`.
  Earlier standalone scripts are archived in `superseded_gpu_preparation/`.
  Driver enforces control AUC >=0.70 before candidates; saves failure outcomes.

## Exact GPU resume procedure

First run `colab sessions` and inspect any existing assignment before allocating.
The wrapper sets the local CA bundle; it does not change authentication.

```bash
bash src/generation/colabx.sh new -s lumen-cycle3-validation --gpu T4
bash src/generation/colabx.sh upload -s lumen-cycle3-validation \
  results/design/2026-09-09-cycle3/colab_validation.py /content/colab_validation.py
bash src/generation/colabx.sh exec -s lumen-cycle3-validation \
  -f scripts/colab_start_validation.py --timeout 60
bash src/generation/colabx.sh exec -s lumen-cycle3-validation \
  -f scripts/colab_poll_validation.py --timeout 60
```

Poll until the exit file exists. Download the archive if present AND process log,
including failed runs, before stopping the session:

```bash
bash src/generation/colabx.sh download -s lumen-cycle3-validation \
  /content/lumen_cycle3_validation.tar.gz results/design/2026-09-09-cycle3/gpu_results.tar.gz
bash src/generation/colabx.sh download -s lumen-cycle3-validation \
  /content/lumen_validation.log results/design/2026-09-09-cycle3/gpu_run.log
bash src/generation/colabx.sh stop -s lumen-cycle3-validation
```

Do not start MD from a smoke result. This first job covers one receptor and multiple
poses; receptor ensembles, native redocking, replicate evaluation and richer MD
remain later engineering/validation work, not completed features.
