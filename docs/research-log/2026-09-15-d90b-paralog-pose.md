# D90b FKBP12/FKBP12.6 pose comparison — identity validation fixed (2026-09-15)

## What was fixed
`src/scoring/d90b_paralog_pose.py` compares the verified GNINA D90b pose in FKBP12
against a local smina pose in FKBP12.6 (1C9H, CA-superposed onto 1FKF). Three
converter/normalization defects were fixed before any pose claim:

1. `skeleton()`: converter-written (obabel pdbqt→sdf) molecules carried
   inconsistent aromaticity flags that made `RemoveHs` attempt kekulization and
   raise `KekulizeException`. Now: copy to RWMol, clear aromaticity on all
   atoms and bonds, set all bonds to SINGLE, then `RemoveHs` with
   `sanitize=False`. Single-bond heavy-atom graphs are the identity test —
   pdbqt does not store bond orders or stereo, so neither can be checked.
2. `skeleton_query()`: `MolToSmarts` converted chiral tags on the query into
   `@`/`@H` SMARTS terms, i.e. chirality + H-count constraints that the
   stereo-stripped converter pose can never satisfy — producing a false
   connectivity mismatch on the FKBP12.6 pose (same 28 atoms / 30 bonds, same
   degree sequence, `matches: 0`). Chiral tags and H bookkeeping are now cleared
   before SMARTS generation, so the query constrains element + connectivity only.
3. RMSD step: `xyz` was read from the raw pose conformer while match tuples index
   the skeleton — the FKBP12 pose retains one non-removable H (29 vs 28 atoms),
   a broadcast crash. Coordinates now come from the skeleton conformers, and the
   query atom order is anchored back to skeleton indices via a self-match
   (canonical SMARTS order ≠ atom order).

## Result
- Identity gate: `connectivity_fkbp12 = True`, `connectivity_fkbp126 = True`
  (both poses verified against the queued D90b SMILES on the heavy-atom graph).
- Receptor CA superposition: RMS 0.79 Å (as in paralog_pose_drift.py).
- **Symmetry-aware, graph-mapped pose RMSD: 6.68 Å** — the FKBP12.6 docked pose
  is a substantially different binding mode, not a rotated copy of the FKBP12 pose.
- Output: `results/selectivity/d90b_paralog_pose.csv`.

## Scope / honesty
- This is a structural plausibility signal only: a different docked pose in
  FKBP12.6 is consistent with — never evidence of — paralog selectivity. No
  ΔΔG is computed; the FKBP12.6 counter-screen remains the decider.
- Identity is verified on element + connectivity only; stereo cannot be
  recovered from pdbqt-derived poses and is not claimed.
- The earlier `paralog_pose_drift.py` index-matched RMSD remains suspect for
  cross-pipeline pairs (different atom ordering); this script's approach is the
  corrected pattern to reuse.

## Verification
`python src/scoring/d90b_paralog_pose.py` → completes, writes CSV, both
connectivity flags True, RMSD 6.68 Å.
