"""Pose-drift analysis for the FKBP12.6 counter-dock (local, CPU).

For each molecule docked into BOTH paralogs (FKBP12: results/selectivity/dock_cycle4
or dock/; FKBP12.6: dock_fkbp126/), superpose the two receptors on CA atoms
(same 1-107 numbering, verified) and measure how far the docked pose moved:
  - pose_rmsd: symmetry-aware heavy-atom RMSD between the FKBP12 pose and the
    FKBP12.6 pose (min over single-bond-skeleton graph isomorphisms)
  - pocket_retain: fraction of ligand heavy atoms still inside the FKBP12 box
A small RMSD means the molecule binds the paralog in the SAME pose -> the
Trp59-contacting surface is tolerated there too (selectivity not structurally
enforced). A large RMSD means the paralog reorients it (partial discrimination
signal, still not a DeltaDeltaG).

Converter caveat: FKBP12 poses carry stereo annotations that pdbqt-derived
FKBP12.6 poses lack, so naive index/stereo comparisons report connectivity
mismatches that are representation artifacts (see the 2026-09-15 deep audit).
Both poses are therefore compared on normalized heavy-atom single-bond
skeletons — the same machinery as d90b_paralog_pose.py — and each pair must
pass a skeleton-isomorphism identity check before its RMSD is computed.

Honest scope: smina poses + dock-score deltas across near-identical pockets are
weak evidence; the FKBP12.6 counter-screen assay remains the decider.

Out: results/selectivity/paralog_pose_drift.csv
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd
from Bio.PDB import Superimposer
from Bio.PDB.Atom import Atom

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src" / "scoring"))
from d90b_paralog_pose import (  # noqa: E402
    ca_map, load_pose, mapped_min_rmsd, skeleton, skeleton_isomorphic)

FKBP12_PDB = ROOT / "data" / "raw" / "structures" / "1FKF.pdb"
FKBP126_PDB = ROOT / "data" / "raw" / "structures" / "1C9H.pdb"
DOCK12 = ROOT / "results" / "selectivity" / "dock_cycle4"
DOCK126 = ROOT / "results" / "selectivity" / "dock_fkbp126"
LEADS12 = ROOT / "results" / "selectivity" / "dock"          # L1-L3 FKBP12 poses
OUT = ROOT / "results" / "selectivity" / "paralog_pose_drift.csv"


def superpose(mobile_ca: dict, ref_ca: dict):
    common = sorted(set(mobile_ca) & set(ref_ca))
    fa = [Atom("CA", c, 0, 1, " ", "CA", i, "C") for i, c in enumerate([ref_ca[k] for k in common])]
    ma = [Atom("CA", c, 0, 1, " ", "CA", i, "C") for i, c in enumerate([mobile_ca[k] for k in common])]
    sup = Superimposer()
    sup.set_atoms(fa, ma)
    return np.array(sup.rotran[0]), np.array(sup.rotran[1]), sup.rms, len(common)


def main() -> int:
    ref = ca_map(FKBP12_PDB)
    mob = ca_map(FKBP126_PDB, "A")
    rot, tran, rms, n = superpose(mob, ref)
    print(f"receptor CA superpose: RMS {rms:.2f} A over {n} CA (FKBP12.6 -> FKBP12 frame)")

    rows = []
    scores12 = {}
    for line in (DOCK126 / "dock_scores_fkbp126.csv").read_text().splitlines()[1:]:
        name, score = line.split(",")
        scores12[name] = float(score)
    for name in sorted(scores12):
        p126 = DOCK126 / f"{name}_dock.sdf"
        p12 = (DOCK12 / f"{name}_dock.sdf") if (DOCK12 / f"{name}_dock.sdf").exists() \
            else (LEADS12 / f"{name}_dock.sdf")
        if not p12.exists():
            continue
        pose12, pose126 = load_pose(p12), load_pose(p126)
        conf = pose126.GetConformer()
        for i in range(conf.GetNumAtoms()):
            pt = np.array(conf.GetAtomPosition(i))
            conf.SetAtomPosition(i, pt @ rot + tran)
        skel12, skel126 = skeleton(pose12), skeleton(pose126)
        if not skeleton_isomorphic(skel12, skel126):
            raise ValueError(f"Pose connectivity mismatch for {name} "
                             "(normalized heavy-atom skeletons differ)")
        rows.append({"ligand": name,
                     "pose_rmsd_paralog": round(mapped_min_rmsd(skel12, skel126), 2),
                     "fkbp126_dock": scores12[name], "n_heavy": skel12.GetNumAtoms(),
                     "connectivity": True})
    df = pd.DataFrame(rows).sort_values("pose_rmsd_paralog")
    df.to_csv(OUT, index=False)
    print(df.to_string(index=False))
    print(f"\n-> {OUT}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
