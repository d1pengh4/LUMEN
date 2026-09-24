# G7 selectivity handles — MD-shortlist makeable series (2026-09-24)

Completes the FKBP12-vs-FKBP12.6 structural selectivity check for the five
MD-validated makeable α-ketoamide candidates, extending the prior L1–L3/R2 handle
analysis. Handles = the only two FKBP12-vs-FKBP12.6 pocket differences (Trp59→Phe,
Ile90→Val): the FKBP12-unique **Trp59 indole-2 ring** and **Ile90 CD1 methyl**. A
selective ligand must gain contact energy there. Docked into FKBP12 (1FKF, smina,
FK506 box, exh 8, seed 42), atomic contacts measured by
`selectivity_handle_atomic.py` (CONTACT < 4.0 Å).

- 4/5 already covered via cross-cycle structural identity (D04de432f1ced =
  C4_bz_3Cl4F, De3f21a808b86 = C4_py_6CN_3, plus C4_py_5F_3, C4_py_6Cl_3 in
  `handle_atomic_cycle4.csv`). D06f130eb01ce (difluoropyridyl cap; the best MD
  candidate) had no cycle-4 twin and was docked + analyzed here (dock_score −8.21).

| candidate (cap) | MD median-max | Trp59 indole-2 (Å / contacts) | Ile90 CD1 (Å / contacts) |
|---|---|---|---|
| D06f130eb01ce (difluoropyridyl) | 3.54 | 3.61 / 2 | 4.57 / 0 |
| De3f21a808b86 (cyanopyridyl) | 3.88 | 3.45 / 3 | 5.02 / 0 |
| C4_py_5F_3 (5-F-pyridyl) | 4.02 | 3.60 / 2 | 4.58 / 0 |
| C4_py_6Cl_3 (6-Cl-pyridyl) | 4.05 | 3.45 / 3 | 5.03 / 0 |
| D04de432f1ced (3-Cl-4-F-benzyl) | 4.60 | 3.62 / 2 | 4.51 / 0 |

## Finding — uniform across the series (same as prior leads)

All five makeable candidates **engage the Trp59 selectivity handle** (3.45–3.62 Å,
2–3 atomic contacts to the FKBP12-unique indole-2 ring) but **none reach Ile90-CD1**
(4.5–5.0 Å, 0 contacts). This reproduces exactly the L1–L3/R2 pattern: FKBP12-vs-
FKBP12.6 selectivity for this chemotype rests on **Trp59 alone**; the Ile90 methyl
is unreached and remains the concrete next-design objective (reaching it would add a
second, orthogonal selectivity handle).

## Scope / caveats (unchanged, honest)

- Contact ≠ ΔΔG. Structural handle engagement is a *plausibility* argument for
  FKBP12-vs-FKBP12.6 selectivity, not a predicted selectivity number — the program
  deliberately emits no ML/structural selectivity score.
- FKBP12.6 also forms a conserved ALK2 complex, so 12.6 avoidance is a hypothesized
  RyR2-safety lever with a possible BMP-efficacy cost, not an unconditional benefit
  (per the 2026-09-03 correction). Both functions must be measured experimentally.
- Decisive selectivity evidence remains the wet-lab **FKBP12.6 counter-screen**
  (and calcineurin/NFAT for non-immunosuppression); FEP is the right tool for this
  small-ΔΔG regime but is resource-gated.

## Consequence

The Layer-1 computational package for the makeable α-ketoamide genus is now
essentially complete: **v3-validated ranking → MD-marginal pose stability
(control-validated) → catalog-routable congeneric synthesis (G4 pre-review) →
Trp59-engaging structural selectivity (this entry)**. All axes point to a novel,
makeable, marginal-but-pocket-bound, Trp59-selective series — a defensible
experimental hypothesis (D06 the best all-round pick), not a >7.0 stable lead. The
decisive gates (real binding, BMP function, calcineurin/NFAT, FKBP12.6) are wet-lab
and unchanged. Output: `results/selectivity/md_shortlist_selectivity.csv`,
`handle_D06.csv`, `dock_cycle4/D06f130eb01ce_dock.sdf`.
