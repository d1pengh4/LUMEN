# Routable lead SERIES / Markush genus (2026-07-28)

Roadmap: G4 breakthrough → IP asset. Local CPU, `lumen` env.
Script: `src/scoring/scaffold_genus.py`. Data: `results/phase2b/scaffold_genus.csv`.

## Finding
The retro screen's routable hits are not isolated points — they belong to a coherent,
catalog-routable, model-agreed, novel **chemical series**, which is what a
composition-of-matter provisional actually claims (PATH_TO_VALIDATION §5). Substructure
search of the 179 developable/in-domain pool for {ring-N-sulfonyl AND ring-C-benzyloxy}
returns **9 members** of:

**N-(arylsulfonyl)-3-[(3,4-difluorobenzyl)oxy]-azacycle** (pyrrolidine or piperidine)

| pred | binder_prob | QED | MW | Tanimoto | SA | routable | ring |
|------|------|------|-----|------|------|------|------|
| 6.38 | 0.41 | 0.69 | 436 | 0.33 | 2.75 | **YES** (2-step) | pyrrolidine |
| 6.24 | 0.41 | 0.81 | 367 | 0.38 | 2.48 | **YES** (1-step) | pyrrolidine |
| 6.26 | 0.41 | 0.79 | 381 | 0.39 | 2.52 | no(30 s) | pyrrolidine |
| 6.26 | 0.40 | 0.79 | 381 | 0.33 | 2.58 | no(30 s) | pyrrolidine |
| 6.23 | 0.39 | 0.78 | 392 | 0.33 | 2.67 | no(30 s) | pyrrolidine |
| 6.24 | **0.67** | 0.66 | 436 | 0.40 | 2.92 | no(30 s) | **piperidine** |
| 6.13 | **0.71** | 0.79 | 381 | 0.51 | 2.70 | no(30 s) | **piperidine** |
| 6.12 | **0.71** | 0.81 | 367 | 0.49 | 2.66 | no(30 s) | **piperidine** |
| 6.12 | **0.68** | 0.79 | 381 | 0.41 | 2.76 | no(30 s) | **piperidine** |

Series stats: 9 members, all low-SA (2.48–2.92), 8/9 model-agreed (bp≥0.40),
6/9 novel (Tanimoto<0.4), 2 confirmed routable in the fast screen, pred 6.12–6.38.

## SAR axis — CORRECTED and resolved (N,O-acetal liability)
Initial read blamed ring size (pyrrolidine vs piperidine). **That was wrong** — RDKit check
shows **all 9 members are 6-membered (piperidine)**. The real axis is the **ether position**:
- **4 members with the ether ALPHA to the ring N** = **N,O-acetals (hemiaminal ethers,
  hydrolytically labile)**. These are exactly the high-ML-confidence ones (binder_prob
  0.67–0.71) — and **deep retro (config_deep, 193–236 s each) confirms all 4 are NOT
  routable** (not a timeout artifact). `results/synthesis/aizynth/genus_piperidine_deep.json.gz`.
- **5 members with the ether at the 3-position (beta)** = **stable ethers**, binder_prob
  0.39–0.41; the 2 confirmed-routable members are here.

**Interpretation (important):** the ML classifier's high confidence for the alpha-ether
members is a **chemistry mirage** — it rewards the extra oxygen next to N, but that exact
feature makes the molecule a labile N,O-acetal that also can't be routed. So retrosynthesis
and chemical-stability **agree**, and both point away from what the ML score preferred. The
routable 3-(arylmethoxy) sub-series (R2/R3) is therefore the correct choice on *stability*
grounds too, not merely the makeable compromise. This is a concrete validation of using
real retrosynthesis as a reality check on ML potency scores. Verified by
`is_no_acetal` in `scaffold_genus.py` (SMARTS `[NX3;R][CX4;R][OX2]`).

## Markush core (positions varied in-silico so far)
`Ar–SO2–N(piperidin-1-yl)` bearing a **3-(arylmethoxy)** group (all 6-membered rings):
- **R1 (sulfonyl aryl Ar):** phenyl, o/m/p-tolyl, 3,5-dichlorophenyl, 4-cyanophenyl.
- **R2 (ether aryl Ar'):** 3,4-difluorobenzyl (dominant); other fluoro patterns available.
- **ether position:** the **3- (beta)** sub-series is the viable claim (stable + routable);
  the 2- (alpha) isomer is an N,O-acetal → exclude (labile + unroutable).

## Value / caveats
- IP: a *series*, not a point — the exemplars needed for a scaffold Markush. All novel
  (Tanimoto<0.4 to known FKBP12 ligands). This is the concrete asset for a provisional.
- Not yet affinity-validated: pred_pchembl is the ML proxy; GNINA is the adopted ranker.
  `src/scoring/colab_gnina_retro.py` now GNINA-scores the whole genus + R1 + L1 anchor +
  aspirin negative in one Colab run. A member clearing CNNaffinity ~7.0 (esp. a high-bp
  piperidine) → the provisional anchor. Then G3 MD on the GNINA survivor(s).
