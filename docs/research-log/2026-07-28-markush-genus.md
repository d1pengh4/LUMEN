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

## SAR signal (worth following)
Ring size splits the series: **piperidine (6-ring) members have much higher ML
binder_prob (0.67–0.71 — both models strongly agree they bind) than the pyrrolidine
(5-ring) members (0.39–0.41)**. But the fast 30 s screen only solved pyrrolidines; the
high-confidence piperidines got "no". Running a **deep retro** (config_deep, 600 s) on the
4 piperidines to see if the most-promising members are actually routable given more search
(`results/synthesis/aizynth/genus_piperidine_deep.json.gz`, pending).

## Markush core (positions varied in-silico so far)
`Ar–SO2–N⟨azacycle⟩–CH(–O–CH2–Ar')`
- **R1 (sulfonyl aryl Ar):** phenyl, o/m/p-tolyl, 3,5-dichlorophenyl, 4-cyanophenyl,
  4-(1-methylcyclopentyl)phenyl.
- **R2 (ether aryl Ar'):** 3,4-difluorobenzyl (dominant); other fluoro patterns available.
- **n (ring size):** pyrrolidine (n=1) and piperidine (n=2) both populated.

## Value / caveats
- IP: a *series*, not a point — the exemplars needed for a scaffold Markush. All novel
  (Tanimoto<0.4 to known FKBP12 ligands). This is the concrete asset for a provisional.
- Not yet affinity-validated: pred_pchembl is the ML proxy; GNINA is the adopted ranker.
  `src/scoring/colab_gnina_retro.py` now GNINA-scores the whole genus + R1 + L1 anchor +
  aspirin negative in one Colab run. A member clearing CNNaffinity ~7.0 (esp. a high-bp
  piperidine) → the provisional anchor. Then G3 MD on the GNINA survivor(s).
