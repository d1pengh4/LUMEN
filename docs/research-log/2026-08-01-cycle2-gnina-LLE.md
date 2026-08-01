# Cycle-2 GNINA: the affinity–lipophilicity Pareto front (2026-08-01)

Colab T4 (warm session). `results/gnina/cycle2_gnina_scored.tsv`. Anchor aspirin 4.51.

## Result — lowering logP costs raw affinity, but raises drug quality (LLE)
| candidate | logP | GNINA | LLE = GNINA − logP |
|---|---|---|---|
| aryl_CC | 4.84 | **6.85** | 2.01 |
| R2 | 4.64 | 6.70 | 2.06 |
| **R2-v2** (4-OMe+aryl) | 3.54 | 6.28 | **2.74** |
| 4F-aryloxy | 3.34 | 6.15 | 2.81 |
| Ph-aryloxy | 3.20 | 6.02 | 2.82 |

- **The affinity↔lipophilicity tradeoff is confirmed by the trusted ranker:** as logP drops
  4.84→3.20, GNINA falls 6.85→6.02. R2-v2's ML pred (6.50) was optimistic; GNINA says 6.28
  (near the known-active mean 6.34). No free lunch.
- **But by ligand-lipophilicity efficiency (LLE), the low-logP analogs are BETTER** (2.7–2.8
  vs 2.0). LLE (potency per unit lipophilicity) is a standard developability/quality metric;
  higher LLE means lower solubility/tox/promiscuity risk per unit potency. So R2-v2 and the
  aryloxy analogs are higher-quality leads despite lower raw affinity.

## Reading — a Pareto front, not a single winner
The optimization mapped a front: **aryl_CC** (max affinity, GNINA 6.85, MD-tight 2.66/3.72,
but lipophilic) ↔ **R2-v2 / aryloxy** (max LLE/developability, GNINA ~6.0–6.3, low logP).
R2 sits in the middle. Which endpoint is the "best lead" is a genuine medicinal-chemistry
judgment (real programs often prefer higher LLE) and is ultimately a wet-lab question.
Honest net: the series now has a characterized affinity–developability tradeoff curve and
lead candidates at both ends, all novel/makeable/clean-alert.

## Next
MD on R2-v2 (shares aryl_CC's rigid 3-aryl scaffold → expect a tight pose) to complete the
high-LLE candidate's profile. Then the decisive step remains wet-lab.
