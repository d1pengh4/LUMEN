# Evidence-driven development session — 2026-09-10

## Goal and adopted method

User requested persistent, goal-directed continuation, with Colab CLI GPU execution.
The project objective remains experimentally testable FKBP12 hypotheses for BMP/PAH,
with separate binding, functional, calcineurin/NFAT and FKBP12.6 evidence requirements.
The current milestone is an evidence-based next-gate decision for 19 cycle-3 candidates.

`../DEVELOPMENT_STRATEGY.md` records the critically reviewed methodology choices.
`../SESSION_STATE.md` is the operational handoff, referenced by AGENTS.md. Each session
must read these documents and update exact results, jobs, failures and next actions.
No full-project pass is inferred from a local filter, plausible route or good RMSD.

## Local baseline and new implementation

- Two-round bounded design completed: 412 canonical structures, 10 strict local
  passes; 7 diverse strict and 12 exploratory structures selected. The reported
  351 new structures are new only relative to scanned historical phase2b CSVs.
- Added RF tree standard deviation and 10th/90th percentile regression predictions
  for all 412 structures. These are uncalibrated ensemble dispersion, not confidence
  intervals or probabilities of binding. The current classifier's random-compound
  negatives do not support a clinical/experimental probability interpretation.
- Added BRENK alerts as review flags. An alpha-diketo alert can overlap the intended
  ketoamide pharmacophore; it is not an automatic rejection or proof of toxicity.
- BMP function, calcineurin risk, FKBP12.6 selectivity, solubility, logD,
  permeability, CYP and hERG status are explicitly `not_evaluated`.
- Preserved all original candidate/score snapshots. `evidence_v1.csv` links queue,
  uncertainty and route status by candidate ID AND canonical SMILES.
- `measured_neighbors.csv` contains three nearest direct-binding references per
  selected candidate (57 records), checked against the trained model's source hash.
  These are anchors for reviewing future analog edits, not candidate activity labels.

## Real retrosynthesis check

Executed the existing local `aizynth` environment with an isolated configuration
pointing to the current repository, rather than the old Documents/PROJECT paths.
Seed 42; MCTS; nominal time limit 30 seconds; iteration limit 100; transforms 7;
return-first enabled. Inputs: aspirin control plus four strict-tier candidates,
ordered by SA within tier. This is an intentionally small first evaluation batch.

| Candidate | Search outcome | Independently audited stock-complete routes | Reactions |
|---|---|---:|---:|
| Aspirin control | solved | 1 | 1 |
| D04de432f1ced | solved | 1 | 4 |
| Df522e1f08f1c | not_found | 0 | — |
| De3f21a808b86 | solved | 1 | 4 |
| D07eb9cd0e7bb | solved | 1 | 4 |

The other 15 candidates were not screened. Saved route collections can contain
incomplete alternatives even when the best route is solved, so each tree was audited.
Vendor availability, prices, reaction conditions/yields and stereochemical execution
remain unverified. Unclassified reaction templates are preserved for chemistry review.
No-route is a budget-dependent search outcome, not chemical impossibility.

Timing caveat: nominal time limits are checked by the backend between expensive
operations, not enforced as wall-clock process deadlines. Two searches took 229.92
and 187.29 seconds; the remaining solved queries took 0.78 and 0.24 seconds, following
the 1.59-second control. Future budget management must allow for this overrun and
backend initialization cost; do not report the configured limit as actual runtime.

## GPU preparation and execution

Two T4 assignments on 2026-09-09 failed with HTTP 503 Service Unavailable. A third
attempt on 2026-09-10 succeeded as `lumen-cycle3-validation`. The generated job is
uploaded and launched detached; process status and artifact retrieval are recorded
in SESSION_STATE.md. Do not reallocate while that session is active.

Before GPU submission, local exact-input preparation exposed MMFF nonconvergence
at the former 200-iteration limit, affecting the first smoke/control molecules.
The iteration cap was raised to 2,000, still requiring convergence. All inputs
then passed: smoke 3/3, enrichment controls 60/60, candidates/references 29/29.
The 29 comprise 19 selected candidates plus 10 historical FINAL_leads rows.
The updated preparation cap is in GNINA manifests; this is a protocol amendment,
not permission to accept unconverged geometries. Superseded scripts are archived.

The new driver runs smoke, then 20 actives/40 presumed decoys at exhaustiveness 8,
five poses, seed 42, receptor 1FKF chain A. It computes tie-aware AUC and permits
candidate evaluation only at AUC >=0.70. This adopts the stricter pre-existing
benchmark requirement (`2026-06-28-docking-benchmark.md`), rather than the historical
GNINA note's 0.65 threshold. No new result was used to set this threshold.
All runs retain commands, hashes, scores, poses and failure outcomes.

This is the first control-first, single-receptor multi-pose check. Receptor ensembles,
native-ligand redocking controls, replicated MD/contact analysis, calibrated uncertainty
and active learning from independent labels are subsequent work, not completed claims.

## Reference-guided design preparation

The FKVP primary studies support using a reference that separates BMP activation
from NFAT/calcineurin effects in their tested systems; they do not validate the
current generated compounds. See the [analog SAR study](https://pmc.ncbi.nlm.nih.gov/articles/PMC6746090/)
and [original FKVP work](https://pmc.ncbi.nlm.nih.gov/articles/PMC7008977/).
The oxtFK paper has related deposited FKBP12 complexes
[6YF0](https://www.rcsb.org/structure/6YF0), [6YF1](https://www.rcsb.org/structure/6YF1),
[6YF2](https://www.rcsb.org/structure/6YF2) and [6YF3](https://www.rcsb.org/structure/6YF3).
These correspond to paper compounds 9, 8, 6 and 10; they must not all be renamed
oxtFK. `src/config/reference_sources.json` records source links and unresolved
machine-readable identity checks. No speculative macrocycle SMILES was generated.

## Reproduction commands

Run with `lumen` Python except the explicitly named `aizynth` command:

```bash
python src/scoring/annotate_uncertainty.py results/design/2026-09-09-cycle3/all_candidates.csv results/design/2026-09-09-cycle3/uncertainty.csv
conda run -n aizynth python src/scoring/screen_design_campaign.py results/design/2026-09-09-cycle3 --limit 4 --seconds 30
python scripts/audit_route_proposals.py results/design/2026-09-09-cycle3/retrosynthesis
python scripts/summarize_design_evidence.py results/design/2026-09-09-cycle3 --output results/design/2026-09-09-cycle3/evidence_v1.csv
python scripts/build_gnina_jobs.py --check
python scripts/build_colab_validation.py results/design/2026-09-09-cycle3
python -m unittest discover -s tests -v
git diff --check
```

Actual local interpreters were `/usr/local/Caskroom/miniforge/base/envs/lumen/bin/python`
and `/usr/local/Caskroom/miniforge/base/envs/aizynth/bin/python`.
Outputs intentionally refuse overwriting; use a new version/directory for reruns.
27 regression tests passed, including Pareto tradeoffs, uncertainty interpretation,
and control-gate direction/ties/incomplete/nonfinite outputs. All nine generated
GNINA jobs match their shared source. GPU outcome is appended after artifact retrieval.

Continuation check: 30 tests now pass, adding downloaded-score/SDF disagreement,
input/identity corruption and mismatched control/candidate receptor checks. Final
evidence assembly includes audited stock-complete route counts; untested route
counts remain missing rather than becoming zero. No final GPU verdict yet.

## Addendum (later 2026-09-10): GPU validation session lost mid-run; recovery + hardening

The control-first GPU validation job (`colab_validation.py`, session
`lumen-cycle3-validation`, T4) did NOT finish. Progress reached **37/60 control
docks** (smoke 3/3), then the Colab runtime was reclaimed at ~19:37.

Evidence of the loss (from `~/.config/colab-cli/colab.log`):
- `POST /api/kernels` and `GET /api/kernels/<id>` returned **HTTP 404** at 19:37 —
  the Jupyter runtime was gone even though a freshly issued proxy token was still
  valid (not an expiry problem).
- The `keep-alive` process (PID 90254) died; the `lumen-cycle3-validation` entry
  disappeared from `~/.config/colab-cli/sessions.json`, so the CLI reports
  "Session not found". Server-side `colab sessions` still lists the VM
  `gpu-t4-s-kkb-ass1c1-b19pw3iob4w9` as `[?]` (disconnected), unreachable by name
  or raw id. A concurrent unrelated `sonics-fetch` CPU session was created at
  ~19:39 and rewrote sessions.json — a plausible contributor to the entry loss.

Loss scope (bounded):
- Partial 37/60 control docks are **unrecoverable** (they lived only on the dead VM;
  the tar archive is written only at job end).
- **Zero candidate results were lost** — candidates run only after all 60 controls
  clear the AUC>=0.70 gate, which had not happened.
- Controls are deterministic (seed 42, fixed CONTROLS list, one receptor) and
  reproduce exactly on re-launch. All local artifacts (evidence_v1, uncertainty,
  retrosynthesis routes for 4 members, 30 tests) are intact on disk.

Root cause + fix:
- Primary trigger was infra flakiness (runtime reclaim + keep-alive death →
  lost session name). Not fully preventable in local code.
- Secondary bug fixed in `scripts/watch_colab_validation.py`: the poll
  `subprocess.run(..., timeout=60)` had no exception guard, so a single transient
  hang raised `TimeoutExpired` and killed the supervisor. Now caught and counted
  as a polling failure (3-strikes still applies); `out.mkdir` uses `exist_ok=True`
  so the watcher can be restarted against the existing download dir.

Cleanup performed: stopped the now-orphaned `complete_colab_campaign.py` (waiting
forever for a `session_released` that can never arrive) and the local terminal-state
waiter. The `[?]` VM cannot be stopped via CLI (name/id both unresolvable); expect
Colab idle-reclaim.

New tool staged for the pending retrosynthesis work: `scripts/retro_screen_resume.py`
(run with the `aizynth` interpreter). Non-destructive companion to
`screen_design_campaign.py`: reuses the original run's `manifest.json` config,
verifies model SHA-256 against that manifest, and processes only queue members whose
`{id}_routes.json` is missing (the **15 `route=not_evaluated`** members), appending to
`retrosynthesis/results_resume.csv` without overwriting the existing 4 route files.
Not yet executed.

### Next-session resume (pick up here)

GPU re-launch is **on hold by user decision**; do GPU-free local work first.

1. Retrosynthesis for the 15 pending queue members (local CPU, ~50 min worst case;
   note the 30s search limit is a soft, not wall-clock, bound):
   ```bash
   conda run -n aizynth python scripts/retro_screen_resume.py results/design/2026-09-09-cycle3
   python scripts/audit_route_proposals.py results/design/2026-09-09-cycle3/retrosynthesis
   python scripts/summarize_design_evidence.py results/design/2026-09-09-cycle3 --output results/design/2026-09-09-cycle3/evidence_v1.csv
   ```
   Then all 19 queue members have a route_status instead of 15 `not_evaluated`.
2. GPU validation, only when the user re-authorizes a new T4: follow the "Exact GPU
   resume procedure" in `docs/SESSION_STATE.md`. The driver `colab_validation.py`
   re-runs controls -> AUC gate -> candidates deterministically. Consider a keep-alive
   liveness check before trusting a long unattended run.
3. Only after a passed control AUC gate: join real GNINA scores into evidence_v2 and
   record the next-gate decision. Full-project passes remain **zero**.

`scripts/` files (watcher, completion, resume) are untracked git working files.
