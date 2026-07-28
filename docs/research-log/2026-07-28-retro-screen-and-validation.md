# Batch retrosynthesis screen + local validation of routable candidates (2026-07-28)

Roadmap: G4 breakthrough (continued). Local CPU/`aizynth`+`lumen`+`lumen-dock`.
Supersedes the slow generational retro-GA (v1/v2) with a faster, predictable batch design.

## Why the pivot
The generational retro-in-loop GA blocked serially on 60 s AiZynth searches and was
running at ~25% after 69 min with an opaque ETA. Replaced with a direct question: does
our ALREADY-EXPLORED chemical space contain a potent AND catalog-routable molecule?

## Method
`src/scoring/retro_screen_prep.py`: pooled all prior generated candidates -> 519 unique
-> developability/in-domain gate -> **179**; computed SA, ranked SA-ascending (routability
prior). `src/scoring/retro_screen.py`: 2 parallel AiZynthFinder workers (RAM-limited
8 GB machine), 30 s/molecule cap, results written unbuffered.

## Retro screen result -- `results/phase2b/retro_screen_routable.csv`
**7/179 catalog-routable.** Best routable ML pred_pchembl **7.02** (vs the prior
synthesizable ceiling ~6.34 and the unroutable high-affinity leads at 7.2-7.8). So the
affinity<->synthesizability trade-off is **not absolute** -- it bends. Honest caveats:
- The pred-7.02 hit `CC(C)(C)C(=O)C(=O)N1CCC[C@H]1c1cccc(-c2ccc(Cl)nc2)c1` is **not new**
  (already in the G4 `ga_synth_retro_x.csv` as solved) and has **binder_prob 0.32**
  (regressor/classifier DISAGREE -> low trust).
- The best *model-agreed* routable is **R2**
  `O=S(=O)(c1cc(Cl)cc(Cl)c1)N1CCC[C@@H](OCc2ccc(F)c(F)c2)C1` pred 6.38, binder_prob 0.41,
  QED 0.69, MW 436, SA 2.75, **2-step** route, ad_tanimoto 0.33 (novel).
- pred_pchembl is the ML proxy; the decisive rank is GNINA (pending, see below).

## Local structural validation of top-3 routable (R1=pred7.02, R2=pred6.38, R3=pred6.24)
Docked into FKBP12 (`src/scoring/dock_routable.py`, smina): dock scores R1 -7.66, R2
**-8.15**, R3 -7.95 (known binders -6.7..-7.6; FK506 -10.3) -> all occupy the pocket,
R2 best.

**Selectivity handles** (`selectivity_handle_atomic.py`, atomic, vs FKBP12.6-lost atoms)
`results/selectivity/routable_handle_contacts.csv`:
| lig | Trp59-indole2 contacts | Ile90-CD1 contacts | total |
|-----|-----|-----|-----|
| L1-L3 (prior leads) | 3 | 0 | 3 |
| **R1** | 5 | **2** (3.69 A) | **7** |
| R2 | 5 | 0 | 5 |
| R3 | 5 | 0 | 5 |
R1 is the **first molecule to contact BOTH selectivity handles** (the Ile90-CD1 objective
the prior atomic analysis flagged for the next cycle) -- and it is routable. All routable
candidates engage Trp59 more than the prior leads (5 vs 3).

**Non-immunosuppression geometry** (`immunosuppression_geometry.py`)
`results/selectivity/immunosuppression_geometry.csv`:
| lig | min dist -> calcineurin (A) | frac atoms engaging |
|-----|-----|-----|
| FK506 (immuno) | 1.00 | 0.68 |
| GPI-1046 (safe) | 1.79 | 0.50 |
| **R2** | 3.20 | **0.33** (safest overall) |
| R3 | 2.96 | 0.40 |
| R1 | **0.92** | 0.50 |

## Reading (honest)
- **R1**: grabs both selectivity handles (unique) BUT reaches calcineurin closer than
  FK506 (0.92 A) and has model disagreement (binder_prob 0.32). High-risk/high-interest.
- **R2**: the best-balanced NEW candidate -- routable in 2 steps, model-agreed, novel
  (Tanimoto 0.33), best dock score (-8.15), safest non-immuno profile (frac 0.33),
  strong Trp59 selectivity contact. Only the single Trp59 handle (no Ile90).
- Nothing is confirmed until **GNINA** (the validated affinity ranker) ranks these:
  `src/scoring/colab_gnina_retro.py` (Colab T4, GPU) is ready, anchored on L1 (prior 7.21).
  STOP-criterion currency remains CNNaffinity >= 7.0.

## Next
Run colab_gnina_retro.py on Colab. If R2 (or any routable) clears CNNaffinity ~7.0, it is
the first potent + makeable + selective + non-immuno lead -> the provisional-patent anchor.
Then MD pose-stability (G3 protocol) on the GNINA survivor(s).
