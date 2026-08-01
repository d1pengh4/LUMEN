# Developability / ADMET-proxy comparison vs known drugs (2026-08-01)

Local CPU (RDKit rule-based). Script `src/scoring/developability_compare.py`;
data `results/phase2b/developability_compare.csv`. Fills a real gap: beyond QED, is the
lead actually developable as an oral drug? All RULE-BASED proxies (not trained ADMET;
hERG/CYP/solubility still need dedicated tools).

## Result
| mol | MW | logP | HBD/HBA | TPSA | QED | SA | Lipinski | Veber | PAINS/Brenk/NIH |
|---|---|---|---|---|---|---|---|---|---|
| R2 (lead) | 436 | 4.64 | 0/3 | 47 | 0.69 | 2.75 | 4/4 | ok | 0/0/0 |
| R3 | 367 | 3.33 | 0/3 | 47 | 0.81 | 2.48 | 4/4 | ok | 0/0/0 |
| aryl_CC (rigid) | 406 | 4.84 | 0/2 | 37 | 0.73 | 2.66 | 4/4 | ok | 0/0/0 |
| aryloxy_O (rigid) | 422 | 4.50 | 0/3 | 47 | 0.73 | 2.72 | 4/4 | ok | 0/0/0 |
| 4-CN (backup) | 392 | 3.21 | 0/4 | 70 | 0.78 | 2.67 | 4/4 | ok | 0/0/0 |
| L1 (potent/hard) | 392 | 1.70 | 1/5 | 87 | 0.72 | 4.05 | 4/4 | ok | 0/1/1 |
| FK506 (approved) | 914 | 6.18 | 3/13 | 195 | 0.16 | 7.19 | 1/4 | FAIL | 0/2/0 |
| GPI-1046 (ref) | 344 | 2.38 | 0/5 | 77 | 0.61 | 2.87 | 4/4 | ok | 0/1/1 |

## Findings (honest)
1. **The genus leads are highly developable:** clean structural alerts (0 PAINS/Brenk/NIH),
   pass Lipinski (4/4) and Veber, high QED (0.69-0.81), low SA (2.5-2.8). They are **far more
   drug-like than FK506** (the approved drug they improve on: MW 914, Veber FAIL, Lipinski
   1/4, 2 Brenk alerts) and cleaner than GPI-1046 (1 Brenk + 1 NIH). Strong developability
   story for the startup case.
2. **New caveat — lipophilicity:** R2 logP 4.64 and aryl_CC 4.84 are on the high side
   (limit 5); high logP raises solubility/tox/promiscuity risk. **R3 (3.33) and 4-CN (3.21)
   are better balanced** → an affinity-vs-developability tradeoff (R2 GNINA 6.70 but lipophilic;
   R3/4-CN lower affinity but cleaner logP). Relevant to final lead selection.
3. The rigidified analogs (aryl_CC, aryloxy_O) keep clean alerts but are also lipophilic
   (logP 4.5-4.8) — lowering logP should be an added objective when validating them.

## Implication
For the startup lead-selection: R2 = best affinity but lipophilic; R3/4-CN = more developable
(logP) at some affinity cost. A future round should co-optimize affinity AND logP (e.g., add a
polar handle / reduce halogen count) while keeping the clean alert profile. Not a blocker —
the series is genuinely drug-like. hERG/CYP/solubility/metabolic-stability still need
dedicated ADMET tools or assays.
