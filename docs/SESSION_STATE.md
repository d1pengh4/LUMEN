# Current session state

Updated: 2026-12-06 (recovered the missing G3 MD run; replicated-control gate now complete). Master roadmap: `docs/ROADMAP.md` (v3, single source of truth).
Governing method (Layer 2): `DEVELOPMENT_STRATEGY.md`. Forward plan: `docs/MEGAPLAN.md`.
Pre-2026-09-13 session layers: `research-log/2026-09-12-session-state-archive.md`.

## NOW

- **CURRENT STATE (2026-12-06; supersedes conflicting entries below).**
  Program remains **LIMITED / computational plateau**, **full_project_passes = 0**.
  D06 is still an experimental hypothesis, not an experimentally validated lead.
  Benchmark-v3 decision unchanged: ranking PASS, rho **0.511966**, n=140, 95% CI
  **[0.373467, 0.629148]**.
- **MD MATRIX NOW COMPLETE (24/24).** Recovered `S1_synth` seed 202 (new T4
  session `lumen-md3`, resume-safe sweep ran only the missing run, session
  released after). **S1_synth (fail anchor) is now 3/3: median max RMSD
  6.13 Å** (seeds 3.36/6.13/8.11), FAIL/DRIFT — corrects the prior 2/3-seed
  value (4.745 Å), which was missing exactly the worst seed. Full replicated-
  control gate is now genuinely complete with correct ordering: **L1 STABLE
  2.51 < R2_genus MARGINAL 3.29 ≈ candidates MARGINAL 3.54–4.59 < S1_synth FAIL
  6.13.** Candidate tiers unchanged: **D06f130eb01ce 3.54 (best, MARGINAL),
  De3f21a808b86 3.88, C4_py_5F_3 4.02, C4_py_6Cl_3 4.05 (all MARGINAL),
  D04de432f1ced 4.59 (FAIL/DRIFT)**; none STABLE. The stray `D04_seed42_1ns.log`
  (outside the named matrix) is pre-existing clutter, untouched.
  Sources: `results/md/2026-09-24-campaign/md_summary.json`;
  `research-log/2026-12-06-md-matrix-completion.md`.
- **OUTREACH:** tracker has **8 sent (2026-10-03), 16 verified but not marked sent,
  1 todo**, 25 targets. No reply/meeting result recorded; mailbox not inspected,
  so actual reply status is unknown. First-batch send is already recorded.
  Source: `docs/outreach/mailmerge/targets_seed.csv`; latest commit `eb9ec47`.
  Filing locally recorded as KR **10-2026-0186259**, D0 **2026-09-29**;
  receipt and legal deadlines not independently verified in this audit.
- **LIVE RESOURCES (2026-12-06):** `lumen-md3` T4 session was allocated for
  the S1-seed-202 recovery and released immediately after
  (`colabx.sh sessions` now reports no active sessions again). Frugal-GPU
  discipline maintained: upload → setup → run only the missing job → stop.
- **NEXT EXECUTABLE STEP:** MD bookkeeping gap (S1 seed 202) is now resolved —
  no further relaunch needed for this campaign. Remaining computationally
  "free" items not yet run: G5 (AlphaFold3 complex, optional/no gate), G6
  (MM-GBSA cross-check, optional). Separately: incorporate user-held outreach
  replies into the tracker, and advance D06 chemistry review/synthesis and
  binding-assay planning (off-keyboard). FKBP12 binding, BMP, calcineurin/NFAT,
  FKBP12.6 selectivity and full ADMET remain unknown; proposed routes are not
  validated synthesis. No blind generation. Logs:
  `docs/research-log/2026-11-01-current-status-audit.md`,
  `docs/research-log/2026-12-06-md-matrix-completion.md`.
  Session changes (2026-12-06): one T4 session run+released, MD log + summary
  regenerated, PROJECT_LOG/SESSION_STATE/research-log updated. No models
  retrained, no new candidates generated, no biological scores invented.

## Historical entries (superseded where inconsistent with NOW)

- **PROVISIONAL FILED → PRIORITY SECURED (출원일 2026-09-29).** KR 임시명세서 출원
  **10-2026-0186259** (출원인=미성년자 본인 / 법정대리인=부모). Priority date secured →
  `docs/patent/FILING_RECORD.md` (D0 2026-09-29; 3대 마감일 해외/PCT **2027-09-29**,
  정식 청구범위 **2027-11-29**). This flips the program to
  **Layer 3 (experimental)**: outreach materials ready (`docs/outreach/`), next = 교수/CRO
  아웃리치 발송 + 변리사 선임 + D06 실물 합성·결합/선택성 시험 (POST_FILING_PLAN Track B).
  Disclosure: private outreach OK now; broad public disclosure only after 변리사 확인.

- **OUTREACH KIT READY (2026-10-03).** `docs/outreach/` + `docs/outreach/mailmerge/`:
  개인화 메일머지 템플릿(국/영) + 1페이지 요약(출원번호 반영) + CRO 브리프(SA 2.98–3.25).
  타깃 명단 `targets_seed.csv` = **24명 이메일 검증(공식/교신저자 출처, 추측 없음) + 1 미확인**;
  한국 6(김인준·진석원·홍승우·장성아·박준빈·김대희) + 국제 18(FKBP 화학 Hausch·Jun Liu·Schreiber;
  PAH/BMP Spiekerkoetter·Morrell·Paul Yu·Hata·ten Dijke·Rabinovitch·Schermuly·Chan·Humbert·Austin·
  Stenmark·Pullamsetti·Seeger·Aldred; 유전 Gräf). 발송은 사용자 본인 계정, 하루 15–25통 배치.

- **PATENT DRAWINGS — ACS 1996 (2026-09-24).** User prioritized accurate figures using academic/industry practice. New 3-page vector PDF + SVG/MOL in `docs/patent/도면_ACS1996_20260924/`, mirrored to `출원자료_D06/02_도면/ACS1996_20260924/`. Official RDKit ACS mode + Arial (ChemDraw not installed); all 5 structures/stereocentres validated, full-size and reduced proof reviewed. This figure task does not close outstanding chemistry/IP evidence issues. No GPU job launched/changed; active job status not rechecked. Next: reconcile/insert these figures into the chosen specification. See `research-log/2026-09-24-patent-drawings-acs.md`.

- **CYCLE-5 (di-cap) NEGATIVE → PLATEAU CONFIRMED (2026-09-24).** Bounded cycle
  after G3 MD + G7. 102 di-substituted pyridylmethyl caps (design_ketoamide_cycle5.py),
  RF-scored + 6 docked. **Both hypotheses refuted on validated signals:** RF pred
  caps at 5.53 (no gain over mono 5.68); every di-cap still misses Ile90-CD1
  (4.5–5.0 Å, 0 contacts), Trp59-only. No candidate warrants GPU MD. The makeable
  α-ketoamide genus is a genuine computational plateau (novel, routable, MD-marginal,
  Trp59-selective, modest potency). **Layer-1 computational pipeline is now
  exhausted; the decisive next move is experimental** — wet-lab FKBP12 binding on
  **D06** (best MD 3.54, catalog-routable, Trp59-selective); Ile90 dual-selectivity
  needs a non-cap scaffold change (future). Detail:
  `research-log/2026-09-24-cycle5-dicap-negative.md`. Recommended next: Path A —
  wet-lab / IP handoff package (GPU-free) then experimental go/no-go.

- **G3 REPLICATED-MD COMPLETE (2026-09-24).** 24/24 runs; controls validate the
  protocol (L1 2.51 STABLE, R2 3.29 MARGINAL, S1 4.75 FAIL — correct tiers).
  **All 5 makeable α-ketoamide candidates MARGINAL, none STABLE** (D06 3.54 best →
  D04 4.60 boundary): pocket-bound but relax ~3.5–4.6 Å from docked pose, R2-class
  not L1-class. **Decision gate = LIMITED/plateau** (no makeable+stable+high-affinity
  lead; ≥7.0 uncalibrated per v3) — not a hard fail: a novel catalog-routable genus
  worth an experimental FKBP12-binding look with an MD-marginal caveat (D06 best).
  Session released, supervisor down, cron/monitor retired. Detail:
  `research-log/2026-09-24-md-campaign-results.md`.
  **Next justified step:** G7 selectivity structural analysis (FKBP12 vs FKBP12.6
  Trp59/Ile90 handles) on the makeable series — GPU-free — to finish the Layer-1
  computational package; then wet-lab handoff (the decisive, off-keyboard gates).

- **BENCHMARK-V3 COMPLETE — GATE PASS (2026-09-24).** 29/29 verified;
  `gpu_evidence/decision.json`: Spearman rho **0.512** (n=140, p 1e-10), 95% CI
  **[0.373, 0.629]** → predeclared gate (rho>=0.30 & lower CI>0) **PASS**. GNINA
  beats every descriptor baseline (MW 0.427 best); scaffold-clustered bootstrap
  [0.327, 0.660] excludes 0. RF vs GNINA on identical 140: RF 0.736 > GNINA 0.512
  (paired diff +0.224 [0.100, 0.357]). A bounded potency-RANKING signal is
  restored (NOT calibrated affinity, NOT enrichment). Generation unlocked within
  scope: RF primary in-domain + GNINA orthogonal cross-check. Biology
  (BMP/calcineurin/FKBP12.6) + ADMET still unknown. Next justified validation:
  replicated MD on top makeable candidates (D04 ketoamide / R2 genus). Detail:
  `research-log/2026-09-24-benchmark-v3-complete-gate-pass.md`. Supervisor
  released, no process running; Monitor stream ended; self-heal cron obsolete.

- **DUAL-RANK + G3 MD PREP done (2026-09-24, local, no GPU).** Applied the
  v3-validated dual signal (RF primary in-domain + GNINA orthogonal) to the
  cycle-3/4 pool (33 unique structures). Makeable+in-domain = 18; they score
  GNINA 6.30–6.86 but RF only 5.43–5.68 (makeable⊥high-RF; every RF≥7.0 is
  route not_found); within-makeable GNINA↔RF Spearman 0.10 → affinity↔synth
  trade-off re-confirmed via validated signals. MEGAPLAN Phase-2 A/B/C thresholds
  (keyed to GNINA≥7.0) are now OBSOLETE (v3: ranking, not calibrated affinity);
  decision must rest on MD pose-stability + biology. **G3 replicated-MD campaign
  LAUNCH-READY** (`results/design/2026-09-24-dual-rank/md_campaign_spec.json`):
  5 shortlist candidates + anchors L1/R2/S1 × 3 seeds = 24 runs, 2 ns,
  100ps NVT+500ps NPT; colab_md compiles. **Execution is the roadmap's
  "needs user go" GPU step — NOT launched.** Detail:
  `research-log/2026-09-24-dual-rank-and-md-prep.md`.

- **User mandate (2026-09-17): continue development after negative results.**
  Do not end with a methodology-only conclusion. GPU completion should resume
  this chat automatically, validate results, diagnose failures, and implement
  the next evidence-driven improvement. Gate failures stay failures; generation
  remains locked until justified ranking evidence exists. See the new strategy
  section for the persistent instruction.
- **RESUMED 2026-09-22 (reality correction).** The 2026-09-17 supervisor PID
  57100 and watcher PID 57110 both died (host churn); the campaign was found in
  `supervision/state.json` as **`paused_clean`, verified 11/29, next `potency_030`,
  `allocation_attempts 3`, session released** — NOT the "live 10/29" the 09-17
  entries below imply. Re-launched under Claude Code (background, plan/session
  unchanged, allocation counter preserved → cap raised to 8, now attempt 4).
  **T4 allocated on attempt 4** (no 503 this time): status `running_batches`,
  Tesla T4 / RDKit 2026.03.6 / NumPy 2.1.3, `potency_030` scoring. Continuation
  is now the Claude Code background process (auto-reinvokes on exit) plus a 20-min
  cron self-check (job `25b8dc26`); the Codex `wake_after_gpu.py` watcher is retired.
  Resume log: `results/validation/2026-09-16-benchmark-v3/supervisor_resume_20260922.log`.
  The 09-17 bullets below are preserved as history; where they say "ACTIVE"/"live"
  read them as superseded by this entry.
- **[SUPERSEDED 2026-09-22 — watcher PID 57110 is dead]** Automatic continuation watcher (2026-09-17): PID 57110, polls every 60 s.
  Script `scripts/wake_after_gpu.py`; watches the current v3 supervisor PID 57100.
  On complete/repair_required/allocation_limit_reached or supervisor exit,
  queues one continuation to thread `01a0aaf0-de36-74f1-a47e-ce13b42b4167`
  using installed `codex queue`. Local host and Codex app-server must stay running.
  State/log/lock under `results/validation/2026-09-16-benchmark-v3/checkpointed_v1/wake/`;
  `watcher.json` currently watching; `delivery.json` appears only on delivery attempt.
  Prior watcher queued the DNS-failure continuation successfully at 03:07 KST;
  receipt archived in `wake/delivered_dns_failure_20260917/`. The queued message
  subsequently arrived in this chat and triggered a turn after recovery. It was
  identified as stale; the second attempt was left running without duplication.
  Rechecked 6/29 checkpoints, plan/runtime/receipt/identity integrity PASS;
  artifact `results/validation/2026-09-16-benchmark-v3/queued_event_recheck_20260917.json`.
  New watcher rearmed at 19:11 KST after the old GPU session was confirmed absent.
  If delivery fails/times out, inspect receipt and thread before retry to avoid
  duplicates. New GPU campaigns need a new watcher tied to their plan/supervisor.
  Stop this watcher if the user cancels: `kill 57110` (does not stop GPU).
  Targeted watcher tests 2 PASS; prior pipeline suite 62 PASS.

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
- **Benchmark-v3 RESUMED (2026-09-17).** Answers the question
  v2 could not: does CNNaffinity rank *measured* potency? Design: 20 reused
  verified actives + 120 new stratified ChEMBL binding-potency molecules
  (Ki/Kd/IC50, median pChEMBL, 5 bins × 24, seed 20260916) = 140 mols,
  29 batches. Predeclared gate: Spearman ρ ≥ 0.30 AND lower 95% bootstrap
  CI > 0. Plan: `results/validation/2026-09-16-benchmark-v3/checkpointed_v1/`,
  plan_id `9502cd7d…`; script `scripts/benchmark_v3_potency.py`.
  Exploratory probe on the 20 reused actives: ρ=0.234 (p=0.32, n=20 —
  underpowered, motivates v3). Log:
  `research-log/2026-09-16-benchmark-v3-potency-ranking.md`.
  **Resumption audit:** local preflight 29/29 PASS (140 evaluation molecules
  plus 3 smoke inputs); donor 13/13 and reuse 5/5 verified. Tests 62 PASS.
  Fixed continuous-label completion and v3 export dispatch in
  `scripts/gnina_checkpoints.py`; frozen plan/runtime/evaluator unchanged.
  **Live at 2026-09-17 20:07 KST:** `running_batches`, 10/29 verified,
  current `potency_025` (runner status/log; supervision counters update only on runner exit). DNS failure ended attempt 1; absent session confirmed.
  T4 allocation succeeded on attempt 2/3; counters preserved. GPU environment
  Tesla T4 / RDKit 2026.03.6 / NumPy 2.1.3 verified.
  potency_020 finished and was accepted at 20:03 (~21 min); potency_025 started.
  At 19:56, potency_020 remote PID8533 CPU138%, elapsed13:53, 4 pose
  tables emitted; fifth molecule searching. Artifact `monitor_20260917_1956.json`
  under the benchmark-v3 root.
  potency_015 completed and CHECKPOINT_VERIFIED at 19:42 after ~17 min.
  Before completion, remote CPU/log progress was confirmed; no restart needed.
  Monitor artifact: `results/validation/2026-09-16-benchmark-v3/monitor_20260917_1942.json`.
  Old attempt/logs preserved; DNS resolution errors now classified transient.
  Attempt `supervised-9ac89b1263ea`; process log `supervisor_recovery_20260917.log`.
  Supervisor PID 57100, session `lumen-benchmark-v3`, max allocation attempts 3.
  Process log: `results/validation/2026-09-16-benchmark-v3/supervisor_20260917.log`.
  Authoritative live state: `checkpointed_v1/supervision/state.json` under that root.
  Preflight: `local_preflight_20260917/report.json`; audit: `audit_20260917.json`.
  Log: `research-log/2026-09-17-benchmark-v3-resumption-audit.md`.
  Selected source records include 148 B + 3 A assay records; confidence missing
  151/151. Mixed assay correlation is not necessarily conservative. Frozen gate
  stays unchanged; supplemental assay/descriptor/new-only diagnostics precede
  interpretation. RF rho 0.749 is retrospective scaffold-CV, not prospective
  candidate validation. Candidate generation remains locked.
- **Composition PASS:** 10,130 eligible source structures yielded 40 unique
  matched decoys; all five descriptor balance gates pass. MW-only AUC 0.505
  (old 0.82875); max absolute SMD 0.20057. Initial 1,159-structure pool failed
  balance; preserved in `local_pool_v3/`; no thresholds relaxed.
  Baseline tests 60 PASS; resumption regression suite 62 PASS. Benchmark-v2
  outcome is FAIL; benchmark-v3 outcome remains pending.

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

## Additional evidence (2026-09-17)

RF deployed training overlaps 101/140 v3 identities and 108/140 scaffolds.
Fixed-recipe scaffold-excluded crossfit completed: rho 0.736229 (140), new-only
0.753508 (120); direct B Ki/Kd 0.793032 (100). Scaffold bootstrap 95%
[0.623258, 0.816575] on fixed OOF predictions (no refit uncertainty).
This is retrospective evidence, not a candidate-release gate. All folds have
zero scaffold/nonstereo-identity overlap. Deployed models unchanged.
Artifacts under `results/validation/2026-09-16-benchmark-v3/`:
`diagnostic_inputs_20260917/`, `rf_crossfit_20260917/`.
Scripts: `benchmark_v3_diagnostics.py`, `benchmark_v3_rf_crossfit.py` in scripts/.
Tests: suite 65 PASS plus new diagnostic tests 3 PASS. Detail and next commands:
`research-log/2026-09-17-rf-crossfit-and-gpu-recovery.md`.
Next: after complete GNINA export run supplemental analysis, then paired comparison
with RF on identical identities/labels; freeze next justified validation.

## Historical objective (2026-09-17; superseded by NOW)

Benchmark-v2 is COMPLETE and the control gate FAILED (AUC 0.55375 < 0.70;
no advantage over descriptor baselines). The chosen post-failure path is a
potency-ranking benchmark: benchmark-v3 is FROZEN (140 molecules, 29
batches, 5 reused with donor provenance); local preflight is complete and the
v3 supervisor has been launched on a dedicated T4 session. Next executable
step: monitor its state and logs; do not launch a duplicate supervisor. Gate is predeclared: Spearman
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
and clean-clone artifact reproducibility remain unverified. The prior deep-audit session used no GPU. Benchmark-v2 is complete and released;
see the newest resumption entry for v3 execution status.

## Historical baseline (condensed; superseded where inconsistent with NOW)

- Scorer map: smina pose-only (enrichment 0.455); RF triage (scaffold AUC 0.993,
  potency ρ 0.749, dual-AD `in_domain`); GNINA historical enrichment 0.799 / biased
  controls 0.76875; property-matched v2 FAIL 0.55375; ML selectivity not learnable (ρ≈0) — structural rules only.
- Historical leads: L1–L3 high-affinity (6.95–7.21) but custom-synthesis cores;
  R2 genus routable but 6.70 / MD-marginal. Affinity↔synthesizability trade-off
  is a historical computational observation; v2 failure limits ranking claims.
- Retrosynthesis: cycle-3 19/19 searched (4 solved/15 not_found); cycle-4 17/17
  solved. Routes are stock-complete proposals — chemistry review unverified.
- Pending gates (unchanged): replicated MD, BMP/calcineurin/FKBP12.6 biology,
  full ADMET. Missing evidence stays "unknown", never a favorable score.

## Historical resume procedure (use NOW before any relaunch)

Benchmark-v2 is COMPLETE (13/13); do not relaunch it. Benchmark-v3 uses
`results/validation/2026-09-16-benchmark-v3/checkpointed_v1/` and dedicated
session `lumen-benchmark-v3`. Inspect `supervision/state.json`, active processes,
and `bash src/generation/colabx.sh sessions` before any relaunch. Never reset
allocation counters silently.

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
