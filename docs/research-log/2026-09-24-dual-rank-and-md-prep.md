# Post-v3 dual-signal re-ranking + G3 replicated-MD prep (2026-09-24)

Follows the benchmark-v3 PASS (`2026-09-24-benchmark-v3-complete-gate-pass.md`).
v3 restored a bounded, evidence-backed potency-RANKING signal, so candidate
selection is unlocked *within scope*. This entry applies that validated dual
signal (RF primary in-domain + GNINA orthogonal) to the existing cycle-3/4
candidate pool and prepares the next roadmap gate (G3 replicated MD). No GPU,
no new generation — re-ranking existing verified candidates only.

## Dual-signal re-ranking of the cycle-3/4 pool

- Pool: cycle-3 (19) + cycle-4 (17) post-GPU candidates = **33 unique isomeric
  structures** (canonicalized; 3 cross-cycle duplicates collapsed).
- Makeable (route `solved`) AND in-domain: **18 unique structures**, all with
  GNINA CNNaffinity and RF pred_pChEMBL / binder_prob.
- **Key tension surfaced by the validated signals:**
  - Makeable set GNINA 6.30–6.86, but RF pred_pChEMBL only **5.43–5.68**
    (uniformly lukewarm on the stronger, retrospective ranker).
  - Every candidate with high RF pred (7.0–7.28: D56a 7.28, D12299 7.06,
    Dfdedd 7.03) is route `not_found` (unmakeable).
  - Within the makeable set, GNINA↔RF Spearman = **0.10** (p 0.69, n 18) — the
    two rankers barely agree on ordering; retain the disagreement (do not
    consensus-average).
- Interpretation: the historical affinity↔synthesizability trade-off is
  re-confirmed through the now-validated signals — the makeable ketoamide
  (C4/D04) family are modest predicted binders; the high-potency structures are
  unroutable. This is a *ranking* statement over predicted potency, not
  calibrated affinity.
- Artifacts: `results/design/2026-09-24-dual-rank/{makeable_dual_ranked.csv,
  md_shortlist.csv}`.

## Roadmap position (corrected for v3)

- ROADMAP G3 (replicated MD on GNINA survivors) is the next PENDING computational
  gate; this shortlist is its input.
- **The MEGAPLAN Phase-2 decision thresholds (A/B/C keyed to GNINA ≥7.0) are now
  obsolete:** v3 showed CNNaffinity is a ranking signal, not calibrated affinity,
  so a ≥7.0 "worth-it" cutoff has no evidentiary basis. Best routable is 6.86
  (non-strict) / 6.788 (strict) — nominally Outcome B/C (plateau) — but the
  decision should rest on MD pose-stability + biology, not the uncalibrated 7.0.
- MD is orthogonal to the affinity ceiling: it tests whether a makeable candidate
  actually *holds its docked pose* (real binding vs lucky docking) — decisive for
  the Layer-1 "worth synthesizing" question regardless of the ranking plateau.

## G3 replicated-MD campaign — LAUNCH-READY (GPU-gated, not launched)

- Spec: `results/design/2026-09-24-dual-rank/{md_campaign_spec.json,
  md_campaign_members.csv}`.
- 8 members × 3 seeds = **24 runs**. Members: 5 shortlist candidates
  (D04de432f1ced, C4_py_6Cl_3, D06f130eb01ce, C4_py_5F_3, De3f21a808b86) +
  3 interpretation anchors with known MD: **L1** (stable, 1.15/1.70 Å),
  **R2_genus** (marginal, 2.90/4.30 Å), **S1_synth** (fail/drift, 2.93/6.04 Å).
- Protocol (upgraded `src/md/colab_md.py`): 100 ps NVT + 500 ps NPT equilibration,
  2 ns production, seeds 42/101/202, ff14SB+GAFF2+TIP3P, docked-pose + production
  RMSD + pocket contact/distance metrics. Replicated (≥3 seeds) to bound the
  single-1-ns uncertainty that flagged the historical R2 result.
- Per-candidate read-out: median max-RMSD across 3 seeds vs the anchors
  (≤~2.9 Å stable like L1/L3; ~3–4.3 marginal like R2; >~5 fail like S1).
- Local readiness: `colab_md.py` + drivers compile PASS. **Execution is the
  roadmap's "needs user go" step** (Colab GPU; overnight T4 supply forced three
  authorized account switches — launching another multi-hour campaign is a user
  decision, not autonomous).

## Unchanged / still unknown

Frozen gates and generation constraints intact; thresholds not relaxed. BMP
function, calcineurin/NFAT, FKBP12.6 selectivity, full ADMET remain *unknown*,
never a favorable score. This entry is candidate triage + gate prep, not a new
biological result.

## G4 synthesis chemistry pre-review (2026-09-24, computational)

Parsed the AiZynthFinder best-route trees for the 5 MD-shortlist candidates
(`{cycle3 retrosynthesis_resume, cycle4 retrosynthesis}/<id>_routes.json`).

- All 5 share a **4-reaction route differing ONLY in the aminomethyl-(hetero)aryl
  cap** — a congeneric series, not 5 independent syntheses.
- Shared building blocks (x5): `CCC(=O)C(=O)O` (2-oxobutanoic acid, alpha-ketoacid),
  `BrCCCCBr` (1,4-dibromobutane), `O=C(OCc1ccccc1)[C@@H]1CCCCN1` (benzyl
  (S)-pipecolate — **chiral pool, so no asymmetric synthesis**).
- Per-candidate cap: 3-Cl-4-F-benzylamine (D04); 6-Cl-pyridin-3-yl (C4_py_6Cl_3);
  difluoropyridinyl (D06); 5-F-pyridin-3-yl (C4_py_5F_3); cyanopyridinyl (De3).
  All small (MW 126-160), standard, commercial-looking.
- Positive: catalog-based (vs L1-L3 custom de-novo cores), parallel/library-friendly
  (cap is the only variable), chiral-pool stereochemistry, no exotic/PAINS steps.
- Caveats (honest): AiZynth stock membership != current vendor availability
  (not_verified — needs a live vendor/price check); templates are retrosynthetic
  suggestions, not validated procedures (alpha-ketoamide + ring-closure need a
  chemist's yield judgment); this is a computational pre-review, NOT expert sign-off.
- Implication: the makeable shortlist is a genuinely catalog-routable congeneric
  series, so **MD pose-stability (G3) is the deciding computational test** and the
  GPU MD is worth running on this set. Artifact:
  `results/design/2026-09-24-dual-rank/g4_chemistry_prereview.json`.
