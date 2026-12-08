# Ile90 selectivity handle: a stereospecific C4-pipecolamide substitution reaches it (local docking only) — 2026-12-08

## Motivation
Every prior lead/candidate in this project (L1-L3, the routable genus, the full cycle-5
di-cap library of 102 molecules) contacts only the Trp59 FKBP12-vs-FKBP12.6 selectivity
handle; none has ever contacted Ile90-CD1 (cycle-5 log: "all still miss Ile90-CD1
(4.5-5.0 A, 0 contacts)"). D06 itself sits at Ile90-CD1 4.57-4.58 A — just outside the
4.5 A contact cutoff. This session mapped D06's docked-pose atom coordinates against the
receptor's FKBP12-unique atoms (`src/scoring/selectivity_handle_atomic.py` geometry) and
found the **closest ligand atom to Ile90-CD1 is not the aryl cap (the part every prior
SAR cycle varied) but the pipecolamide ring itself, specifically C4** (the ring carbon
two bonds from both the ring nitrogen and the C2 stereocenter) — a position no design
cycle has substituted.

## What was tested
Six C4-substituted D06 analogs (gem-diF, Me, F, Et, OH, plus the unsubstituted control),
built with RDKit/SMILES edits, docked locally (smina, same protocol/box as
`src/scoring/dock_cycle4.py`: receptor `results/phase1/docking/receptor.pdbqt`, box
centered on 1FKF's native FK506, exhaustiveness 8). Measured with the project's existing,
unmodified `selectivity_handle_atomic.py` (4.5 A contact cutoff).

Single-seed screen: only **D06_4Me reached Ile90-CD1 (3.77 A, 1 contact)**; gem-diF/F/Et/OH
all stayed at 4.6-4.7 A (0 contacts), i.e. a small methyl specifically closed the gap that
a difluoro, a bigger ethyl, or a polar OH did not.

## Robustness check (3 docking seeds, both C4 stereoisomers, explicit SMILES)
The first screen left the new C4 stereocenter unspecified (obabel picks arbitrarily), so
this was re-run with explicit (R)- and (S)-C4-methyl SMILES, 3 smina seeds each, plus the
control re-docked 3x for a determinism check:

| Candidate | seeds | Trp59 min (A) | Ile90-CD1 min (A) | Ile90 contact |
|---|---|---|---|---|
| D06 (control) | 3/3 | 3.60-3.61 (reproducible) | 4.57-4.58 | 0/3 |
| D06_4Me, (R)-C4 | 3/3 | 3.71-3.73 | 5.25-5.30 | 0/3 |
| D06_4Me, (S)-C4 | 3/3 | 3.08-3.10 | 3.73-3.80 | **3/3** |

The control reproduces to within 0.01 A across seeds (confirms the local smina protocol
is deterministic enough here for this comparison). The two C4 epimers cleanly diverge:
**(S)-C4-methyl robustly contacts Ile90-CD1 (~3.7-3.8 A) in all 3 seeds; (R)-C4-methyl
does not (~5.3 A) in any.** This is a stereospecific, reproducible local-docking signal,
not a single lucky pose. Docking score (smina, not an affinity measure per this project's
own established finding, enrichment ROC-AUC 0.455) stayed reasonable: D06_4Me -7.63 vs
control -8.21 kcal/mol (not pocket-ejected).

## What this is and is not
This is the first candidate structure in the project's history to geometrically contact
**both** FKBP12-selectivity handles (Trp59 AND Ile90-CD1) simultaneously, via a position
(pipecolamide C4) no prior design cycle touched. It is a **local-docking structural
hypothesis only**:
- Single scoring method (smina pose, not GNINA-validated affinity, not MD pose-stability).
- (S)-4-methylpipecolic acid is itself a known/catalog chiral building block class, so this
  substitution should not, on its face, break the established 4-step catalog route — but
  that has not been checked with AiZynthFinder.
- Contact distance (3.7-3.8 A) is a geometric proxy for a selectivity hypothesis, not a
  measured or even GNINA-ranked affinity/selectivity value. No biological conclusion
  follows from this alone.
- Not yet GNINA-scored, not MD-tested, not retro-synthesized.

## Next steps
1. **AiZynth route-check — DONE (2026-12-08).** Fixed a stale absolute path in
   `results/synthesis/aizynth/config_fast.yml` (referenced the pre-move repo
   location `/Users/choieuro/Documents/PROJECT/LUMEN/...`; all required model/stock
   files actually live under the current repo at `data/external/aizynth/` — a
   config bug, not a missing-asset problem). With the worker fixed:
   - D06 (control): `solved=1, steps=4` — matches the project's established route.
   - **D06_4Me_S (the Ile90-reaching candidate): `solved=1, steps=5`** — still
     catalog-routable; the extra methyl costs exactly one additional step and does
     not break the route. This is the first candidate in the project's history to
     pass both the Ile90-contact geometric screen AND retrosynthesis in the same
     molecule.
2. **GNINA rescoring — DONE (2026-12-08, Colab T4, 3 seeds: 42/101/202).**
   New campaign `colab_gnina_ile90` (`src/config/gnina_campaigns.json` ->
   `src/scoring/colab_gnina_ile90.py`), scoring D06_ctrl, D06_4MeS, D06_4MeR, the
   L1 historical anchor, and aspirin together each run.

   | molecule | seed42 | seed101 | seed202 | median |
   |---|---:|---:|---:|---:|
   | D06_ctrl | 6.828 | 6.751 | 6.769 | **6.77** (matches prior cycle-4 6.769/6.77 almost exactly) |
   | D06_4MeS (Ile90 contact) | 7.071 | 7.196 | 7.412 | **7.23** |
   | D06_4MeR (no Ile90 contact) | 6.734 | 7.096 | 7.329 | 7.10 |
   | L1 (anchor, historical 7.21) | 6.542 | 6.721 | 6.924 | **6.72** |
   | aspirin (neg ref) | 4.316 | 4.394 | 4.326 | 4.33 (consistent with historical ~4.5) |

   **Encouraging, consistent signal:** D06_4MeS scores above D06_ctrl in all 3
   seeds (median +0.46), and above D06_4MeR in all 3 seeds too (+0.34, +0.10,
   +0.08 — real but narrowing). GNINA (which has no knowledge of the Ile90-contact
   geometry) independently ranks the Ile90-contacting (S) isomer above the
   non-contacting (R) isomer every time — a second, orthogonal signal agreeing
   with the docking-based hypothesis, though the margin shrinks with seed and
   should not be oversold.

   **Important caveat — the L1 anchor did NOT reproduce its historical value.**
   L1 scored 6.54-6.92 (median 6.72) here vs the established **7.21** from the
   2026-07-02 HQ rescore, consistently low across all 3 seeds (not a single bad
   draw). D06_ctrl and aspirin, by contrast, matched their historical values
   closely. Likely cause: this ad-hoc VM had a freshly pip-installed RDKit
   (2026.09.3), not the version-pinned/frozen environment the historical GNINA
   campaigns used; L1 is a larger, more flexible multi-ring scaffold than D06,
   so a different ETKDG conformer seed landing is more consequential for it.
   **Consequence: absolute scores from this run are not directly comparable to
   the historical ≥7.0 STOP-criterion currency** (which was already uncalibrated
   per benchmark-v2/v3 — this adds a second, independent reason not to read
   D06_4MeS's 7.07-7.41 as "clearing 7.0" in the historical sense). The
   *within-run, same-environment* ordering (D06_4MeS > D06_4MeR > D06_ctrl) is
   self-consistent and interpretable; the cross-run absolute comparison is not,
   until re-run in a version-pinned environment matching the historical pipeline.
3. This remains the natural next-generation candidate for the makeable series
   (first ever to geometrically address both selectivity handles, stay
   catalog-routable, AND show a consistent, orthogonal GNINA uplift) but the
   evidence is layered with real caveats above — still requires the same
   experimental validation cascade (Tier 1-2) as D06; does not change the
   program's LIMITED/plateau computational status or reduce the need for
   wet-lab data. Infra: fixed a project-wide gnina CUDA-12-on-CUDA-13-VM issue
   in the shared `src/scoring/gnina_runtime.py` (mirrors the existing fix in
   `src/md/colab_md.py`) -- benefits every `colab_gnina_*.py` script, not just
   this one.

Files: `results/selectivity/dock_ile90_explore/{*_dock.sdf, ile90_explore_contacts.csv,
ile90_robustness.csv}`. Candidate SMILES recorded in-script
(`/tmp/ile90_candidates.csv`, `/tmp/ile90_robust.csv` — not committed, regenerate from
this log's SMILES if needed): D06_4Me (S) =
`CC1(C(=O)C(=O)N2CC[C@H](C)C[C@H]2C(=O)NCc2cnc(F)c(F)c2)CCCC1`.
