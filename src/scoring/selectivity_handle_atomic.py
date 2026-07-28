"""Atomic-resolution FKBP12-selectivity handle analysis (local, CPU).

Refines the G7 binary "contacts Trp59/Ile90" check. FKBP12 -> FKBP12.6 is exactly two
conservative pocket mutations: Trp59->Phe and Ile90->Val. So the atoms present in
FKBP12 but ABSENT in FKBP12.6 are:
  Trp59 second indole ring : NE1, CE3, CZ2, CZ3, CH2   (Phe has only the first ring)
  Ile90 extra methyl       : CD1                        (Val lacks it)
A lead heavy atom in contact with one of THOSE atoms exploits binding surface that
FKBP12.6 physically cannot present -> the structural basis of FKBP12-over-12.6 selectivity.
This needs no learned score and no mutant rebuild: it reads it straight off the FKBP12
docked poses (results/selectivity/dock/), so it respects the project's no-unvalidated-
selectivity-score rule.

Out: results/selectivity/handle_atomic_contacts.csv
"""
from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd
from rdkit import Chem

ROOT = Path(__file__).resolve().parents[2]
DOCK = ROOT / "results" / "selectivity" / "dock"
RECEPTOR = DOCK / "receptor.pdb"
CONTACT = 4.5   # A, heavy-atom contact

# atoms unique to FKBP12 (lost in the FKBP12.6 Trp59->Phe / Ile90->Val substitutions)
UNIQUE = {("TRP", 59): {"NE1", "CE3", "CZ2", "CZ3", "CH2"},
          ("ILE", 90): {"CD1"}}


def receptor_unique_atoms() -> dict[str, np.ndarray]:
    """Return {handle_label: (N,3) coords} for the FKBP12-unique atoms."""
    out: dict[str, list] = {"Trp59_indole2": [], "Ile90_CD1": []}
    for line in RECEPTOR.read_text().splitlines():
        if not line.startswith("ATOM"):
            continue
        resn, resi, atom = line[17:20].strip(), int(line[22:26]), line[12:16].strip()
        key = (resn, resi)
        if key in UNIQUE and atom in UNIQUE[key]:
            xyz = [float(line[30:38]), float(line[38:46]), float(line[46:54])]
            out["Trp59_indole2" if resn == "TRP" else "Ile90_CD1"].append(xyz)
    return {k: np.array(v) for k, v in out.items()}


def lig_xyz(lead: str) -> np.ndarray:
    m = Chem.MolFromMolFile(str(DOCK / f"{lead}_dock.sdf"), removeHs=True)
    c = m.GetConformer()
    return np.array([list(c.GetAtomPosition(i)) for i in range(m.GetNumAtoms())])


def main() -> int:
    handles = receptor_unique_atoms()
    print("FKBP12-unique handle atoms: "
          f"Trp59 indole-2 {len(handles['Trp59_indole2'])}, Ile90 CD1 {len(handles['Ile90_CD1'])}", flush=True)
    rows = []
    for lead in ("L1", "L2", "L3"):
        lig = lig_xyz(lead)
        rec = {}
        for hname, hxyz in handles.items():
            d = np.linalg.norm(lig[:, None, :] - hxyz[None, :, :], axis=2)
            rec[f"{hname}_min_A"] = round(float(d.min()), 2)
            rec[f"{hname}_contacts"] = int((d.min(axis=1) < CONTACT).sum())
        rec["ligand"] = lead
        rec["total_selectivity_contacts"] = rec["Trp59_indole2_contacts"] + rec["Ile90_CD1_contacts"]
        rows.append(rec)
        print(f"[{lead}] Trp59-indole2 min {rec['Trp59_indole2_min_A']} A "
              f"({rec['Trp59_indole2_contacts']} contacts) | "
              f"Ile90-CD1 min {rec['Ile90_CD1_min_A']} A ({rec['Ile90_CD1_contacts']}) | "
              f"total {rec['total_selectivity_contacts']}", flush=True)

    df = pd.DataFrame(rows)[["ligand", "Trp59_indole2_min_A", "Trp59_indole2_contacts",
                             "Ile90_CD1_min_A", "Ile90_CD1_contacts",
                             "total_selectivity_contacts"]]
    out = ROOT / "results" / "selectivity" / "handle_atomic_contacts.csv"
    df.to_csv(out, index=False)
    print(f"\n[done] -> {out}\n")
    print(df.to_string(index=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
