# Benchmark-v3 COMPLETE — potency-ranking gate PASS (2026-09-24)

## Outcome

The frozen v3 potency-ranking benchmark completed 29/29 and **PASSED** its
predeclared gate. This is the first positive scoring-signal result since the
v2 property-matched control gate FAILED (AUC 0.554, no descriptor advantage).

### Frozen gate (predeclared: Spearman rho >= 0.30 AND lower 95% bootstrap CI > 0)
- `gpu_evidence/decision.json`: **spearman_rho 0.5120**, p 1.01e-10, n 140,
  percentile-95 bootstrap **[0.3735, 0.6291]** (seed 20260916, 10,000 reps),
  `potency_ranking_passed: true`, `next_step: use_ranking_within_bounded_scope`.
- Both conditions met: rho 0.512 >= 0.30 and lower CI 0.373 > 0. **PASS.**
- Scope (verbatim): "CNNaffinity vs median pChEMBL (mixed Ki/Kd/IC50 assays);
  conservative ranking test, not calibrated affinity." full_project_passes = 0.

### Supplemental diagnostics (`supplemental_diagnostics/diagnostics.json`, no replacement gate)
- Subsets: all(140) 0.512; assay_B_only(137) 0.526; **new_only(120) 0.629**;
  reuse_only(20) 0.280 (underpowered — matches the earlier n=20 probe rho 0.234);
  direct_B Ki/Kd(100) 0.454.
- **Descriptor baselines (the v2 confound check): MW 0.427, HBA 0.373, logP 0.361,
  HBD 0.353, rotatable_bonds 0.109.** GNINA 0.512 exceeds every single-descriptor
  baseline — unlike v2, where GNINA had NO advantage over descriptors.
- Scaffold-clustered bootstrap (100 clusters, 2,000 reps, seed 20260917):
  95% [0.327, 0.660] — excludes 0, robust to scaffold structure.

### RF vs GNINA on the identical 140 identities (`benchmark_v3_rf_crossfit`)
- GNINA (physics, prospective): rho **0.512**.
- RF400 (retrospective, scaffold-excluded OOF, Morgan r2/2048): rho **0.736**.
- Paired bootstrap of (RF - GNINA), seed 20260924, 10,000 reps: diff +0.224,
  95% CI **[0.100, 0.357]**, RF > GNINA in 100% of resamples → RF is the
  significantly stronger potency ranker.

## Interpretation

Two distinct, now-validated ranking signals with different roles:
- **RF** is the stronger *retrospective* potency ranker (0.736), but it is a QSAR
  model and only trustworthy inside its Tanimoto applicability domain.
- **GNINA CNNaffinity** is a weaker but genuine *physics-based* potency ranking
  signal (0.512) that beats simple descriptors and generalizes across scaffolds —
  useful as an orthogonal cross-check where RF is out-of-domain.

This restores a bounded, evidence-backed ranking capability that v2 had removed.
It is a *ranking* result over measured potency, NOT calibrated affinity and NOT
active/decoy enrichment; the old CNNaffinity >= 7.0 currency remains uncalibrated.

## Consequence / next step

`next_step = use_ranking_within_bounded_scope`. Candidate ranking is unlocked
**within scope**: use RF as the primary in-domain potency ranker and GNINA as an
orthogonal physics cross-check (retain disagreements). Missing biology
(BMP function, calcineurin/NFAT, FKBP12.6 selectivity) and full ADMET remain
unknown, never a favorable score; frozen gates and generation constraints are
unchanged and thresholds were not relaxed. Justified next validation: replicated
MD on the top makeable candidates (D04 ketoamide family / R2 genus) under matched
conditions, informed by both rankers; a cycle-5 design remains optional and must
carry its AD caveat.

## Provenance
- Evidence: `results/validation/2026-09-16-benchmark-v3/gpu_evidence/{decision.json,
  evidence.csv,manifest.json}`; `supplemental_diagnostics/diagnostics.json`;
  `rf_crossfit_20260917/predictions.csv`.
- Campaign ran across three Colab accounts (T4 exhaustion on the first two forced
  authorized account switches); checkpointed resume kept 29/29 lossless. Transport
  transients hardened mid-run: session-drop 404/401, remote-poll TimeoutError,
  closed-WS frame, and TLS SSLEOFError are now all classified transient
  (commits on 2026-09-22..24). Supervisor liveness checks use the `[s]upervise…`
  bracket pattern to avoid monitor/cron self-match.
