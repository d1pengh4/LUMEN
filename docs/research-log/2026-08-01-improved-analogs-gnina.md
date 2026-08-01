# GNINA of the optimized analogs + pocket-ensemble probe (2026-08-01)

Colab T4 via CLI. Data: `results/gnina/improved_gnina_scored.tsv`,
`results/pocket_ensemble/`. Anchors pass (L1 7.04 = prior; aspirin 4.51).

## Rigidification WORKS — improves affinity while cutting flexibility
| analog | change | GNINA | rot bonds | vs R2 |
|---|---|---|---|---|
| **aryl_CC** | 3-aryl direct (no ether O) | **6.85** | 3 | +0.15 |
| **aryloxy_O** | 3-aryloxy (no benzylic CH2) | 6.82 | 4 | +0.12 |
| 4-CN backup | — | 6.64 | 5 | −0.06 |
| R2 (control) | −O−CH2−Ar | 6.70 | 5 | 0 |
| 4-OMe (low-logP) | polar sulfonyl | 6.32 | 5 | −0.38 |
| L1 (anchor) | — | 7.04 | — | — |
| aspirin (neg) | — | 4.51 | — | — |

- **Both rigidified analogs BEAT R2 on GNINA (6.85, 6.82 vs 6.70) while having FEWER
  rotatable bonds (3, 4 vs 5).** Pre-organization did not cost affinity — it improved it.
  aryl_CC is the new best genus-class candidate on affinity + rigidity. MD (pending) will
  test whether the reduced flexibility also gives a tighter pose (R2 was marginal).
- **Honest tradeoff persists:** the low-logP 4-OMe analog LOST affinity (6.32) — reducing
  lipophilicity dropped it below the known-active mean. And aryl_CC itself is MORE lipophilic
  (logP 4.84 vs R2 4.64). So no single analog is best on all axes; the next round must
  combine rigidity + a polar handle (affinity + logP together).

## Pocket-ensemble druggability probe — INCONCLUSIVE (honest)
Ran fpocket on the FKBP12 chain of 5 crystal structures (1FKF/2PPN/1B6C/1TCO/1F40) to ask
whether a more-druggable conformation exists (potency-ceiling probe). The top-ranked pocket
per structure is NOT reliably the FK506 site (fpocket ranks by its own score; 1F40's 0.42/980
is a large surface cleft, not the drug pocket), so the numbers are not comparable and do not
support a claim. A proper cryptic-pocket search needs enhanced-sampling MD + site-matched
pocket detection (bigger GPU effort). Recorded as a negative/inconclusive probe, not a finding.
