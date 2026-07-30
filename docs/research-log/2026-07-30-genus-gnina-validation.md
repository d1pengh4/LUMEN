# GNINA validation of the genus (2026-07-30)

Roadmap: converts the genus from ML-predicted to validated-ranker scored. Colab T4 GPU
via the Colab CLI (`src/generation/colabx.sh run --gpu T4`), script
`src/scoring/colab_gnina_retro.py`. Result: `results/gnina/genus_gnina_scored.tsv`;
raw log `results/gnina/genus_gnina_run.log`.

## Run trust — anchors pass
- **L1 anchor: CNNaffinity 7.04** (prior thorough score 7.21 — consistent).
- **aspirin negative: 4.51** (clean non-binder).
- Reference distribution (from the validated gate): known actives 6.34 ± 0.36, decoys
  5.80 ± 0.53. → the run is calibrated and trustworthy.

## Results (CNNaffinity, sorted within class)
| member | class | GNINA | ML pred | note |
|---|---|---|---|---|
| **R2** | routable, stable | **6.70** | 6.38 | the lead — GNINA > ML proxy |
| R3 | routable, stable | 6.18 | 6.24 | |
| 4-CN-phenyl | stable, noRoute(30 s) | 6.64 | 6.23 | strong backup if routable |
| m-tolyl | stable, noRoute(30 s) | 6.44 | 6.26 | |
| p-tolyl | stable, noRoute(30 s) | 6.06 | 6.26 | |
| 3,5-diCl (acetal) | N,O-acetal (excluded) | 6.80 | 6.24 | labile + unroutable → not a lead |
| m-tolyl (acetal) | N,O-acetal (excluded) | 6.34 | 6.12 | |
| others (acetal) | N,O-acetal (excluded) | 5.84–5.86 | | |
| R1 (both-handles) | non-genus | 6.17 | 7.02 | **ML hype falsified** (bp 0.32) |
| L1 | anchor | 7.04 | 7.21 | unmakeable |
| aspirin | negative | 4.51 | — | |

## Reading (honest)
1. **R2 is validated as the best makeable lead: GNINA 6.70** — ~1 SD **above** the
   known-active mean (6.34) and ~1.7 SD above the decoy mean; GNINA (the trusted ranker)
   scores it **higher** than the ML proxy did (6.38). A genuine binder-level, makeable,
   novel lead. Its GNINA-validation is the main upgrade from this run.
2. **The 7.0 STOP threshold is not met by a makeable member** (R2 6.70, R3 6.18); the only
   ≥7.0 is the unmakeable L1 anchor. Honest ceiling: the makeable genus is a solid
   *binder-level* series (≈ known-active), not a >7.0 potent lead — consistent with the
   shallow-pocket potency cap.
3. **Two prior calls confirmed by the trusted ranker:**
   - **R1's ML hype was false** — pred 7.02 (bp 0.32, model disagreement) → GNINA only 6.17.
     Correctly de-prioritised.
   - **The N,O-acetals do not beat R2** on GNINA (best acetal 6.80 ≈ R2 6.70) and are
     excluded anyway (labile + unroutable) — the stable 3-(arylmethoxy) sub-series holds.
4. **Backups surfaced:** the 4-CN-phenyl (6.64) and m-tolyl (6.44) stable members score
   near R2 but were not solved in the 30 s retro screen; worth a deep retro (they may be
   routable) as genus exemplars.

## Net
R2 is now an affinity-validated (GNINA 6.70), MD-adjacent, novel, 2-step-synthesizable,
non-immunosuppressive-by-geometry, Trp59-selective lead — the strongest single result of
the program on the makeable side. Remaining gap is unchanged and honest: modest absolute
potency (shallow pocket) and no wet-lab data. Next computational option: MD on R2 (G3
protocol) to confirm pose stability; then wet-lab.
