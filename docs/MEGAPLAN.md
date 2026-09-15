# LUMEN MEGAPLAN — historical execution plan

> Status note (2026-09-15): the starting snapshot and Phase 0/1 prerequisites below
> are historical. Cycle-4 is complete. The current next step is benchmark bias
> validation, authorized for efficient GPU use; see `SESSION_STATE.md`,
> `ROADMAP.md`, and `research-log/2026-09-15-benchmark-v2-plan.md`.
> Do not repeat old OAuth, repository cleanup, or GPU approval requests from this
> snapshot. Route not_found is not proof of synthetic impossibility.

One-sentence summary: preserve six weeks of uncommitted evidence, run the prepared
cycle-4 control-first GNINA gate, then let the result pick the endgame (bounded
continuation toward a "worth synthesizing" shortlist, or the honest LIMITED wrap-up
as a methodology paper).

Status: drafted 2026-09-13. Subordinate to `docs/ROADMAP.md` (v3) for goals/gates and
`docs/DEVELOPMENT_STRATEGY.md` for method discipline. Update `docs/SESSION_STATE.md`
as phases complete; record every numeric/artifact gate in a dated research log and
`docs/PROJECT_LOG.md`.

## Verified starting snapshot (2026-09-13)

- `full_project_passes = 0`. Cycle-3 complete: control AUC 0.76875 PASS; only hit
  ≥7.0 (`D90b7bb152662` 7.104) is route not_found; route-solved candidates cap ~6.79.
- Cycle-4 prepared, not executed: 17/17 routable cap-representatives frozen in
  `results/design/2026-09-12-cycle4/checkpointed_gpu_v1/plan.json` (18 batches:
  smoke 3 + 60 controls + 21 candidate/reference entries incl. 4 cycle-3 anchors
  REF_D04_679, REF_De3_673, REF_D07_657, REF_D90b_710_nomake).
- GPU blocker: colab-cli OAuth expired. Prior supervisor attempt ended
  `repair_required` (`checkpointed_gpu_v1/supervision/state.json`). Re-auth is an
  interactive user action; no GPU step can start before it.
- Repo hygiene: 93 uncommitted items (52 modified + 41 untracked) vs the
  "commit every work unit" convention; last commit 2026-08-02. `scripts/` and
  `tests/` are entirely untracked.
- Tests: unittest-based (no pytest installed). Canonical command per README:
  `python -m unittest discover -s tests -v`. Latest recorded suite: 46 passed.
- Envs present locally: `lumen`, `lumen-dock`, `aizynth` (miniforge).

---

## PHASE 0 — Repo hygiene & evidence preservation (local, no GPU)

Goal: nothing valuable exists only in the working tree; repo is clean, bisectable,
and every September work unit is a traceable commit. ~0.5 day of keyboard work.

### 0.1 Safety snapshot first
Before splitting commits, capture the full working tree on a scratch branch so any
splitting mistake is recoverable:
```bash
git checkout -b wip/pre-megaplan-snapshot
git add -A && git commit -m "WIP snapshot before megaplan commit split"
git checkout master
```
The branch is a safety net, not a deliverable; delete it once Phase 0 verifies clean.

### 0.2 Commit the backlog in work units (proposed split)
Group by the work units already recorded in the research logs; verify each file's
diff against its log before staging. Suggested order:

| # | Commit | Contents |
|---|--------|----------|
| C1 | Session continuity & governance layer | `AGENTS.md`, `REALPLAN.md`, `docs/DEVELOPMENT_STRATEGY.md`, `docs/SESSION_STATE.md`, `docs/ROADMAP.md`, `docs/PROJECT_LOG.md`, `docs/TECH_ROADMAP.md`, `README.md` |
| C2 | Data/model hardening (2026-09-03 + 09-09 integrity) | `src/data/*`, `src/config/*` (incl. new `gnina_campaigns.json`, `reference_sources.json`), `src/scoring/{train_affinity_model,score_molecules,pipeline_io,local_tools,gnina_runtime,gnina_validation}.py`, `models/training_metrics.json`, `tests/test_pipeline_integrity.py`, `tests/verify_model_upgrade.py`, `.gitignore`, `pyproject.toml` + `research-log/2026-09-03-*`, `2026-09-09-pipeline-integrity-upgrade.md` |
| C3 | Codebase hardening (2026-09-09) | Remaining modified `src/scoring/*`, `src/generation/*`, `src/md/colab_md.py`, `src/structure/*`, `tests/test_hardening.py`, `scripts/validate_hardening.py` + `research-log/2026-09-09-code-review.md`, `-codebase-hardening.md` |
| C4 | Cycle-3 design campaign | `src/generation/iterative_design.py`, `src/data/build_anchor_set.py`, `src/scoring/{annotate_uncertainty,screen_design_campaign,retro_status}.py`, `scripts/{retro_screen_resume,audit_route_proposals,map_candidate_references,summarize_design_evidence,render_candidate_sheet}.py`, `tests/{test_iterative_design,test_retro_resume,test_uncertainty}.py` + `research-log/2026-09-09-design-campaign-plan.md`, `2026-09-10-evidence-driven-development.md`, `2026-09-11-claude-handoff-review.md` |
| C5 | Checkpointed GPU infrastructure | `scripts/{gnina_checkpoints,run_checkpointed_colab,supervise_checkpointed_gpu,build_colab_validation,build_gnina_jobs,colab_start_validation,colab_poll_validation,watch_colab_validation,complete_colab_campaign,finalize_colab_evidence,review_completed_campaign}.py`, `src/md/{colab_md_campaign_driver,colab_md_smoke_driver,summarize_md_logs}.py`, `tests/{test_gnina_checkpoints,test_gpu_evidence,test_gpu_supervisor,test_campaign_review}.py` + `research-log/2026-09-11-checkpointed-gpu-recovery.md`, `2026-09-11-gpu-checkpoint-validation.md`, `2026-09-12-{gpu-resume,hydrogen-parser-recovery,post-gpu-review-plan,progress-report}.md` |
| C6 | Cycle-4 targeted redesign | `src/generation/design_ketoamide_cycle4.py`, `scripts/retro_screen_cycle4.py` + `research-log/2026-09-12-cycle4-tradeoff-redesign.md` |

Commit messages: concise imperative subjects matching repo style (`Add ...`,
`Cycle-N ...`), with the exact gate numbers from the corresponding research log in
the body. Generated-with-Devin trailer per repo convention.

### 0.3 Working-tree cleanup (needs user disposition on 4 items)
| File | Recommendation |
|---|---|
| `co.md`, `codex-session-*.md`, `codexhavetoreadthis.txt` | Agent-session dumps, not project artifacts. Move to a gitignored `attic/` (or delete — user call). |
| `docs/IP_DOSSIER 2.md` | Stray duplicate (135 vs 142 lines). Diff against `IP_DOSSIER.md`, merge any unique content, remove the stray. |
| `models/training_metrics.json` | Commit (model provenance; only `*.joblib` binaries are ignored). |
| `notebooks/`, `configs/` | Inspect; commit `.gitkeep`-style placeholders only if referenced by docs. |

Add `attic/` and any session-dump patterns to `.gitignore` in the same commit.

### 0.4 SESSION_STATE.md compression
Restructure to: current banner (≤15 lines: what is true now, what runs next, what is
blocked on) → "Completed baseline" → archive pointer. Move the layered HISTORICAL
blocks into `docs/research-log/2026-09-12-session-state-archive.md`. Entry cost for
the next session should be one screenful.

### 0.5 Phase-0 verification
- `git status` clean except intended gitignored files.
- `python -m unittest discover -s tests -v` — all pass (baseline: 46).
- `git log --oneline` shows C1–C6 as separate units; `wip/pre-megaplan-snapshot`
  retained until verified, then deleted.
- `docs/SESSION_STATE.md` updated to post-commit state.

---

## PHASE 1 — Cycle-4 GPU validation (blocked on user)

Goal: matched-control-validated GNINA scores for the 17 routable cycle-4
candidates, against the 4 cycle-3 anchors. Success criterion (from
`research-log/2026-09-12-cycle4-tradeoff-redesign.md`): **a routable cap at
CNNaffinity ≥ 7.0** — the first makeable-AND-potent candidate.

### 1.1 Prerequisites (user actions — cannot be automated)
1. **Re-authorize colab-cli** (interactive OAuth; the expired grant caused the
   2026-09-12 `repair_required` state). Then verify: `colab sessions` lists cleanly.
2. **GPU go/no-go** — explicit user authorization (frugal T4, detached, stop after).

### 1.2 Pre-flight (agent, local)
- Inspect `checkpointed_gpu_v1/supervision/state.json` — stale `repair_required`
  record is expected; verify no live process/session before relaunch
  (`colab sessions`, `ps aux | grep supervise`). Never run two supervisors.
- Confirm plan integrity: `plan.json` hashes match `gpu_queue.csv` /
  `reference_rescore.csv` / `runtime.py` / `source.pdb` on disk.
- `python -m unittest discover -s tests -v` pass (guards the runner itself).

### 1.3 Launch (detached supervisor — allocates T4, retries transient 503s,
###     verifies each batch, exports terminal evidence, releases the session)
```bash
nohup /usr/local/Caskroom/miniforge/base/envs/lumen/bin/python \
  scripts/supervise_checkpointed_gpu.py \
  --plan results/design/2026-09-12-cycle4/checkpointed_gpu_v1 \
  --campaign results/design/2026-09-12-cycle4 \
  --output results/design/2026-09-12-cycle4/gpu_evidence_checkpointed \
  --session lumen-cycle4-validation \
  >> results/design/2026-09-12-cycle4/supervisor_run.log 2>&1 &
```
Monitor via `supervision/state.json` (`verified_batches`, `next_batch`) and
`supervisor.log`. Do not duplicate the supervisor; do not stop the VM while
batches verify. Batches: 18 total (1 smoke + 12 control + 5 candidate).

### 1.4 Gates (mandatory, unchanged protocol)
- Smoke 3/3 must complete before controls.
- **Control gate: tie-aware AUC ≥ 0.70** across 60 controls before any candidate
  claim. A failed gate = protocol/infrastructure failure, not a candidate result.
- Candidate scores count only from verified checkpoints (SDF property re-check,
  input-hash and receptor/binary identity match).

### 1.5 Post-run review + evidence integration
```bash
python scripts/review_completed_campaign.py results/design/2026-09-12-cycle4 \
  --export results/design/2026-09-12-cycle4/gpu_evidence_checkpointed \
  --output results/design/2026-09-12-cycle4/post_gpu_review
```
Produces `candidate_review.csv` / `review.json` / `provenance.json` (route audit +
Pareto axes; descriptive fronts do not change the prospective gates). Compare
against anchors: makeable ceiling D04 = 6.79; unmakeable best D90b = 7.10.

### 1.6 Record
- New `docs/research-log/2026-MM-DD-cycle4-gnina.md` with exact numbers, control
  AUC, per-candidate CNNaffinity, session name, artifact hashes.
- Update `docs/PROJECT_LOG.md` and `docs/SESSION_STATE.md`; commit as one work unit.

### 1.7 Failure handling
- Transient transport/503: supervisor retries automatically — do not intervene.
- `repair_required`: read preserved logs and state before any action; a saved
  execution failure is a terminal diagnostic, not a retry case.
- Runtime lost mid-campaign: verified checkpoints survive; relaunch the same
  supervisor command — it resumes at `next_batch`. Never restart blindly.

---

## PHASE 2 — Decision gate (data picks the branch)

Anchors for interpretation: cycle-3 makeable ceiling **6.79**, unmakeable best
**7.10**, historical shallow-pocket span ~6.5–7.2.

| Outcome | Definition | Branch |
|---|---|---|
| **A — break** | ≥1 routable candidate ≥7.0 | Phase 3-A: prove-out path (MD + review) |
| **B — bend** | best routable 6.80–6.99 | Plateau rule applies: improvement vs 6.79 <0.1 across two comparable GNINA rounds → plateau review; likely Phase 3-B |
| **C — flat** | best routable ≤6.79 | Plateau confirmed → Phase 3-B (LIMITED) |
| **D — invalid** | control AUC <0.70 or incomplete export | No candidate claims; diagnose protocol, rerun only with user GPU go |

Honesty constraint: the project STOP criterion needs ≥3 makeable+novel ≥7.0 — one
cycle-4 hit cannot satisfy it. Outcome A proves the trade-off is *breakable*; the
user then chooses between a bounded continuation (Phase 3-A) and LIMITED anyway.

---

## PHASE 3-A — Prove-out path (only on Outcome A)

Ordered, each step gated:

1. **Structural checks (local, hours):** Trp59/Ile90 atomic contact analysis
   (`src/scoring/selectivity_handle_atomic.py`), non-immunosuppression geometry
   (`immunosuppression_geometry.py`) on the hit's docked pose.
2. **Route chemistry review (local):** the AiZynth 4-reaction proposals are
   stock-complete but chemistry-unverified — flag difficult transformations,
   confirm no hidden stereochemistry issues before calling it "makeable".
3. **G3 replicated MD (GPU, needs user go):** the upgraded `src/md/colab_md.py`
   protocol (explicit seeds, 100 ps NVT + 500 ps NPT equilibration, ≥3 seeds,
   pocket contact metrics) on the hit + matched anchors (L1, R2). First gate: a
   short smoke run of the new barostat/context path — this was prepared but never
   run. Verdict categories: stable / marginal (R2 precedent) / dissociates.
4. **"Worth synthesizing" assessment:** all of {GNINA ≥7.0, routable, MD not a
   fail, developability gates, novel Tanimoto <0.4} → the Layer-3 unlock condition.
5. **User decision:** single hit → Layer 3, or one bounded cycle-5 (same
   playbook: enumerate near-caps → routability screen → GNINA) to seek a 2nd–3rd
   ≥7.0 routable. Cap total generated ~3–4k (frugal rule). No blind regeneration.

## PHASE 3-B — LIMITED wrap-up (Outcomes B/C, or user-declared)

The methodology paper becomes the deliverable; cycle-3/4 data makes it stronger:
1. Update `docs/paper/manuscript_{EN,KO}.md` + SI: add the matched-control
   checkpointed campaign (AUC 0.76875), the explicit affinity↔synthesizability
   trade-off in validated data, the fast-ML-vs-GNINA decorrelation finding, and
   the checkpointed-runner engineering methodology. Every number traces to
   `PROJECT_LOG.md`; regenerate affected figures.
2. Refresh `docs/MANUSCRIPT_DRAFT.md` framing: honest negatives + reproducible
   gated pipeline as the contribution; candidates as hypotheses.
3. Keep the provisional-patent option open: paper = disclosure, so file before
   any public posting if IP remains desired (see `docs/IP_DOSSIER.md`).

## PHASE 3-C — Layer 3 entry (only after a "worth synthesizing" shortlist)

Per `REALPLAN.md` / `docs/PATH_TO_VALIDATION.md` — ordered, budgeted:
1. Candidate freeze (SMILES/InChI/hashes, versioned L-IDs) → computation audit.
2. Prior art/IP check (PubChem/ChEMBL/SciFinder/patents) **before any public
   disclosure** — Layer-2 rule; repo stays private.
3. Medchem review → CRO/custom-synthesis quote (~$8–25k, 2–4 mo for ~2 leads).
4. Decisive assay stack: Tier 1 FKBP12 binding (FP/PPIase, ~$5–15k) → Tier 2
   calcineurin/NFAT + FKBP12.6 counter-screens (~$10–25k). That dataset is the
   seed-investment gate.
5. No collaborator contact, no public structure disclosure, no spending without
   explicit user authorization at each step.

---

## PHASE 4 — Engineering debt (parallel, optional, keyboard-only)

- **Test gate discipline:** `python -m unittest discover -s tests -v` before every
  commit touching `scripts/` or `src/` (already the de facto rule; make it
  explicit in AGENTS.md). Optional: minimal CI workflow later — repo is private,
  so low priority.
- **GNINA script consolidation:** future campaigns should emit jobs via
  `src/scoring/gnina_runtime.py` rather than a new `colab_gnina_*.py` per round
  (10 near-duplicates exist; keep the historical ones untouched).
- **Doc hygiene rule:** SESSION_STATE stays ≤1 screen of current state; older
  layers archive to research-log, not accumulate.

---

## Cross-cutting constraints (Layer 2, restated)

- No candidate claim without a passed matched-control gate; missing biology stays
  "unknown", never a favorable score.
- No public structure disclosure or collaborator contact without user
  authorization (protects the provisional option).
- Frugal GPU: named T4 sessions only, detached, released after each campaign.
- Every work unit: dated research log + PROJECT_LOG numbers + commit.
- Report to the user in Korean.

## What the user must decide/provide

1. **Now (Phase 0):** disposition of `co.md`, `codex-session-*.md`,
   `codexhavetoreadthis.txt`, `docs/IP_DOSSIER 2.md` (attic vs delete vs merge).
2. **Phase 1 gate:** colab-cli re-auth (interactive) + GPU go for the frozen
   cycle-4 plan.
3. **Phase 2→3:** on Outcome A — Layer 3 vs one bounded cycle-5; on B/C —
   confirm LIMITED wrap-up.
