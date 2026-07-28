# Atomic-resolution FKBP12-selectivity handle analysis (2026-07-28)

Roadmap: G7 refinement. Local CPU, `lumen` env.
Script: `src/scoring/selectivity_handle_atomic.py`.
Output: `results/selectivity/handle_atomic_contacts.csv`.

## Why
G7 established FKBP12 vs FKBP12.6 differ at only two conservative pocket residues
(Trp59->Phe, Ile90->Val) and reported, at residue level, that L2/L3 "contact both". For
a patent-grade selectivity argument that residue-level check is too coarse: what matters
is contact to the specific atoms that are PRESENT in FKBP12 but ABSENT in FKBP12.6:
  - Trp59 second indole ring: NE1, CE3, CZ2, CZ3, CH2  (Phe has only the first ring)
  - Ile90 extra methyl: CD1                            (Val lacks it)
Contact to those atoms = binding surface FKBP12.6 physically cannot present. Measured
straight off the FKBP12 docked poses; no mutant rebuild, no learned score.

## Result (heavy-atom contact < 4.5 A)
| lead | Trp59-indole2 min (A) | Trp59 contacts | Ile90-CD1 min (A) | Ile90 contacts |
|------|-----|-----|-----|-----|
| L1 | 3.44 | 3 | 5.79 | 0 |
| L2 | 3.87 | 3 | 5.00 | 0 |
| L3 | 3.73 | 3 | 4.59 | 0 |

## Finding (honest, corrects a prior over-claim)
- **Trp59 handle is real and engaged by all three leads** (3 contacts each at 3.4-3.9 A
  to the indole-2 atoms that vanish in FKBP12.6). Solid structural basis for FKBP12>12.6.
- **The Ile90 handle is NOT exploited.** No lead contacts Ile90-CD1 within 4.5 A
  (min 4.59-5.79 A); the earlier residue-level "contacts Ile90" was contact to the
  *shared* backbone/CB, not to the selectivity-relevant methyl. L3 is closest (4.59 A).
- Net: the leads' FKBP12-selectivity rests on **Trp59 alone**. Reaching Ile90-CD1 is a
  concrete objective for the next generation cycle (grow a small hydrophobic vector
  toward Ile90-CD1 to add a second, independent handle). Under-promising here is the
  right call for the IP case; the decisive test remains the FKBP12.6 counter-screen.
