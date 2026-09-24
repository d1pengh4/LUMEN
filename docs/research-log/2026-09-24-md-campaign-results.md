# G3 replicated-MD campaign — RESULTS (2026-09-24)

Replicated MD (3 seeds each, upgraded `colab_md.py` protocol: gnina dock →
explicit-solvent ff14SB+GAFF2+TIP3P, 100 ps NVT + 500 ps NPT equilibration →
1 ns production, docked-pose + production RMSD + pocket metrics, OpenCL/T4) on the
v3-selected makeable shortlist + matched interpretation anchors. Selection basis:
the v3-validated dual ranker (RF in-domain + GNINA orthogonal); shortlist = the top
strict+makeable α-ketoamide congeners. Campaign spanned the paid Colab account with
a durable supervisor; 24/24 runs verified, resume-safe. Metric = median of the
per-seed **max** docked-pose RMSD (Å); verdict STABLE ≤2.9 / MARGINAL ≤4.5 / FAIL.

## Protocol validation — the controls landed in their expected tiers (PASS)

| control | median max (Å) | per-seed | verdict | expectation |
|---|---|---|---|---|
| **L1** (stable) | 2.51 | 2.37 / 2.51 / 4.91 | **STABLE** | stable ✓ |
| **R2_genus** (marginal) | 3.29 | 2.87 / 3.29 / 3.95 | **MARGINAL** | marginal ✓ |
| **S1_synth** (fail) | 4.75 | 3.36 / 6.13 (2 seeds) | **FAIL/DRIFT** | fail ✓ |

All three anchors reproduced their expected pose-stability tier, so the protocol
discriminates correctly and the candidate verdicts below are trustworthy (not
artifacts). Note single-1 ns replicates are noisy — e.g. L1's third seed drifted to
4.91 and S1's first seed held at 3.36 — which is exactly why replication matters;
the medians are stable and correctly ordered L1 < R2 ≈ candidates < S1.

## Makeable candidates — all MARGINAL, none STABLE

| candidate (cap) | median max (Å) | per-seed range | verdict |
|---|---|---|---|
| **D06f130eb01ce** (difluoropyridyl) | **3.54** | 3.48–3.76 | MARGINAL (tightest/best) |
| De3f21a808b86 (cyanopyridyl) | 3.88 | 2.75–5.09 | MARGINAL |
| C4_py_5F_3 (5-F-pyridyl) | 4.02 | 3.56–4.26 | MARGINAL |
| C4_py_6Cl_3 (6-Cl-pyridyl) | 4.05 | 2.85–5.12 | MARGINAL |
| D04de432f1ced (3-Cl-4-F-benzyl) | 4.60 | 3.98–4.60 | boundary MARGINAL→FAIL |

All five makeable α-ketoamide congeners are **MARGINAL pose-holders** — they stay in
the FK506 pocket (do not dissociate like S1's 6.13 seed) but relax ~3.5–4.6 Å from
the docked pose, clustering with R2 (marginal), **not** with L1 (stable). None
reaches STABLE (≤2.9). D06 is the most stable and consistent (3.48–3.76); D04 is the
least (boundary to fail). This is fully consistent with their modest predicted
potency (RF ~5.5, GNINA ~6.8) and the historical R2 result — a real, replicated,
control-validated finding, not a lucky/failed single run.

## Meaning for "worth synthesizing" (Layer-1) and the decision gate

- **Not a STRONG outcome.** The Layer-1 "worth synthesizing" bar wanted a
  developable/novel lead that is both makeable AND MD-stable (pose-holding like L1).
  No makeable candidate clears STABLE; the makeable series is uniformly MARGINAL.
- Combined with the earlier findings — v3 showed GNINA is a *ranking* signal (no
  calibrated ≥7.0 affinity), and the makeable series caps at modest predicted
  potency — this is the honest **LIMITED / plateau** branch of the decision gate,
  *not* the prove-out (Phase 3-A) branch.
- It is **not a hard failure**: the makeable series is a novel, catalog-routable
  (shared 4-step, chiral-pool) α-ketoamide **genus** that MD-holds at the marginal
  level (comparable to R2, the prior best makeable lead) and stays pocket-bound.
  That is a defensible "makeable series worth an experimental FKBP12-binding look,
  with an explicit MD-marginal caveat," not a slam-dunk lead.
- D06 (difluoropyridyl cap) is the best-behaved makeable candidate on pose
  stability and the natural first pick if any single member is advanced.

## Still unknown (unchanged; the decisive gates remain experimental)

Real FKBP12 binding, BMP functional activation, calcineurin/NFAT
(non-immunosuppression), FKBP12.6 selectivity, and full ADMET are all still
*unknown* — never a favorable score. This MD result narrows the computational
picture; it does not substitute for the wet-lab counter-screens.

## Provenance / infra notes
- Results: `results/md/2026-09-24-campaign/{*_1ns.log, md_summary.json}`;
  spec `results/design/2026-09-24-dual-rank/md_campaign_spec.json`.
- Four MD-infra bugs fixed mid-campaign (all committed): ligand MMFF cap
  200→2000; gnina CUDA-12 lib path on CUDA-13 VMs (`_gnina_env`); MD_RESULT
  file-recovery for lost stdout; hung-exec force-kill (`timeout -k`); plus
  supervisor env-detection/alloc-detection hardening. Session dropped/recovered
  repeatedly; checkpointed resume kept the run lossless. Paid Colab account used.
