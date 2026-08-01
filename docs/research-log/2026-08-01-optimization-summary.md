# Lead-optimization program summary (2026-08-01, ~5 h autonomous)

Two data-driven optimization cycles on the R2 (genus) lead, each validated by GNINA + MD on
Colab GPU. Goal: fix R2's two weaknesses — marginal MD pose (flexible ether linker) and high
logP (4.64). Full lead landscape:

| candidate | GNINA | LLE (=GNINA−logP) | MD mean/max (Å) | logP | rotB | QED | note |
|---|---|---|---|---|---|---|---|
| R2 (start) | 6.70 | 2.06 | 2.90 / 4.30 | 4.64 | 5 | 0.69 | balanced original |
| **aryl_CC** | **6.85** | 2.01 | **2.66 / 3.72** | 4.84 | 3 | 0.73 | best affinity + best pose; lipophilic |
| **R2-v2** (4-OMe+aryl) | 6.28 | **2.74** | 2.71 / 4.30 | **3.54** | 4 | **0.83** | best LLE/developability; pose marginal |
| 4F-aryloxy | 6.15 | 2.81 | — | 3.34 | 4 | 0.83 | high LLE |
| Ph-aryloxy | 6.02 | 2.82 | — | 3.20 | 4 | 0.85 | high LLE |

All are novel (Tanimoto ~0.33–0.37), makeable, clean structural alerts (0 PAINS/Brenk/NIH).

## Honest findings
1. **Rigidification works and transfers to real metrics:** aryl_CC (3-aryl direct, rotB 3)
   improved BOTH affinity (GNINA 6.85 > R2 6.70) AND MD pose (2.66/3.72 vs R2 2.90/4.30,
   returns to 2.25). This is the clearest single improvement — aryl_CC is the best new lead
   on the potency/pose axis.
2. **Affinity↔lipophilicity is a hard tradeoff (GNINA-confirmed):** lowering logP (4.84→3.20)
   dropped GNINA (6.85→6.02). R2-v2's ML pred (6.50) was optimistic; GNINA 6.28.
3. **But LLE (drug quality) favors the low-logP end:** R2-v2/aryloxy have LLE 2.7–2.8 vs
   aryl_CC/R2 ~2.0 — higher potency-per-lipophilicity, better developability.
4. **No single dominant winner:** the rigid-scaffold pose benefit did NOT transfer to R2-v2
   (its polar 4-OMe sulfonyl changed the binding → pose marginal like R2). So the program
   mapped a genuine **Pareto front**: aryl_CC (affinity+pose) ↔ R2-v2/aryloxy (LLE/logP),
   R2 in the middle.

## Net for the program
The genus lead now has a characterized affinity–developability tradeoff curve with validated
candidates at both ends. If forced to pick one new lead: **aryl_CC** (GNINA 6.85 + tightest
MD + makeable + novel) is the strongest single improvement over R2; **R2-v2** is the
developability-optimal alternative. The choice between potency and developability is a
standard medicinal-chemistry decision that only wet-lab data can settle. All results remain
computational predictions.

## Also delivered this session
- Target-config layer (`src/config/targets.py`) — pipeline as a target-agnostic engine (platform).
- Pocket-ensemble probe recorded as inconclusive (proper cryptic-pocket search needs enhanced sampling).
