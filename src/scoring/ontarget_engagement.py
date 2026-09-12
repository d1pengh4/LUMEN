"""ON-target mechanism grounding: do the leads occupy the FKBP12 surface that binds and
inhibits the BMP/TGF type-I receptor? (local, CPU).

Mechanism: FKBP12 caps the GS region of BMP/TGF type-I receptors and represses signaling;
FK506-pocket occupancy relieves this repression -> BMP signaling up (the therapeutic effect,
JCI 2013). The FK506 pocket overlaps the receptor-binding surface by 88% (impact_levers),
so a pocket-filling ligand is positioned to DISRUPT the inhibitory FKBP12-receptor complex.
This measures, for each lead pose, how far it reaches toward the receptor when FKBP12 is
placed in the 1B6C (FKBP12 + TGF-b type-I receptor) frame -- the ON-target analog of the
calcineurin (OFF-target) geometry in immunosuppression_geometry.py.

Out: results/selectivity/ontarget_engagement.csv
"""
from __future__ import annotations
import warnings
from pathlib import Path

import numpy as np
import pandas as pd
from Bio.PDB import PDBParser, Superimposer
from Bio.PDB.Atom import Atom
from rdkit import Chem

warnings.filterwarnings("ignore")
ROOT = Path(__file__).resolve().parents[2]
RAW = ROOT / "data" / "raw" / "structures"
parser = PDBParser(QUIET=True)
CONTACT = 6.0

# FK506-pocket residues that also touch the receptor (from impact_levers): the surface a
# ligand must occupy to antagonise the inhibitory complex.
IFACE_POCKET = {26, 36, 37, 42, 46, 53, 54, 55, 56, 59, 82, 87, 90, 91, 99}


def ca_map(chain):
    return {r.id[1]: r["CA"].coord for r in chain if r.id[0] == " " and "CA" in r}


def transform_to_1b6c(mobile_chain, ref_ca):
    mob = ca_map(mobile_chain)
    common = sorted(set(mob) & set(ref_ca))
    if len(common) < 3:
        raise ValueError("Insufficient matching CA atoms for structural alignment")
    fa = [Atom("CA", ref_ca[i], 0, 1, " ", "CA", n, "C") for n, i in enumerate(common)]
    ma = [Atom("CA", mob[i], 0, 1, " ", "CA", n, "C") for n, i in enumerate(common)]
    sup = Superimposer(); sup.set_atoms(fa, ma)
    return np.array(sup.rotran[0]), np.array(sup.rotran[1]), sup.rms


def lig_sdf(path):
    m = Chem.MolFromMolFile(str(path), removeHs=True); c = m.GetConformer()
    return np.array([list(c.GetAtomPosition(i)) for i in range(m.GetNumAtoms())])


def main() -> int:
    b6c = parser.get_structure("1b6c", RAW / "1B6C.pdb")[0]
    ref_ca = ca_map(b6c["A"])                                   # FKBP12 in 1B6C
    recept = np.array([a.coord for a in b6c["B"].get_atoms()
                       if a.element != "H" and a.get_parent().id[0] == " "])

    rows = []

    def add(label, receptor_pdb, chain_id, sdf):
        s = parser.get_structure(label, receptor_pdb)[0]
        rot, tran, rms = transform_to_1b6c(s[chain_id], ref_ca)
        lig = lig_sdf(sdf) @ rot + tran
        d = np.linalg.norm(lig[:, None, :] - recept[None, :, :], axis=2)
        rows.append({"lead": label,
                     "min_dist_to_receptor": round(float(d.min()), 2),
                     "atoms_within_6A_receptor": int((d.min(axis=1) < CONTACT).sum()),
                     "align_rms": round(rms, 2)})
        print(f"[{label}] min->receptor {rows[-1]['min_dist_to_receptor']} A, "
              f"atoms<6A {rows[-1]['atoms_within_6A_receptor']} (align {rms:.2f})", flush=True)

    DOCK = ROOT / "results" / "selectivity" / "dock"
    ROUT = ROOT / "results" / "selectivity" / "dock_routable"
    for l in ("L1", "L2", "L3"):
        add(l, DOCK / "receptor.pdb", "A", DOCK / f"{l}_dock.sdf")
    for r in ("R1", "R2", "R3"):
        if (ROUT / f"{r}_dock.sdf").exists():
            add(r, ROUT / "receptor.pdb", "A", ROUT / f"{r}_dock.sdf")

    df = pd.DataFrame(rows)
    df.to_csv(ROOT / "results" / "selectivity" / "ontarget_engagement.csv", index=False)
    print(f"\nReceptor-interface pocket residues a ligand should occupy: {sorted(IFACE_POCKET)}")
    print("Geometric overlap with the 1B6C receptor is a structural hypothesis only.")
    print("These distances do not measure BMP activation or calcineurin recruitment.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
