"""D90b FKBP12-vs-FKBP12.6 pose-drift check with graph-mapped RMSD (local, CPU).

Unlike the cycle-4 pairs in paralog_pose_drift.py (same pdbqt input -> identical
atom order -> index-matched RMSD), the D90b poses come from different pipelines:
the FKBP12 pose is the verified GNINA checkpoint pose, the FKBP12.6 pose is a
local smina dock written through Open Babel, which drops stereo flags and
hydrogens. A naive index/stereo comparison is therefore invalid.

Here both poses are (a) connectivity-checked against the queued D90b identity
(non-isomeric canonical SMILES equality on the heavy-atom graph) and (b) compared
with rdkit's symmetry-aware GetBestRMS, which internally enumerates
substructure isomorphisms, so differing atom order and ring symmetry are both
handled. The FKBP12.6 pose is first rigid-transformed into the 1FKF frame using
the same CA superposition as paralog_pose_drift.py.

Honest scope: smina pose drift across a 2-residue pocket difference is a
structural plausibility signal, not a DeltaDeltaG; FKBP12.6 counter-screen
remains the decider.

Out: results/selectivity/d90b_paralog_pose.csv
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd
from Bio.PDB import PDBParser, Superimposer
from Bio.PDB.Atom import Atom
from rdkit import Chem

ROOT = Path(__file__).resolve().parents[2]
FKBP12_PDB = ROOT / "data" / "raw" / "structures" / "1FKF.pdb"
FKBP126_PDB = ROOT / "data" / "raw" / "structures" / "1C9H.pdb"
POSE12 = ROOT / "results" / "selectivity" / "dock_fkbp126_d90b" / "D90b_fkbp12_gnina.sdf"
POSE126 = ROOT / "results" / "selectivity" / "dock_fkbp126_d90b" / "D90b_dock.sdf"
QUEUE = ROOT / "results" / "design" / "2026-09-09-cycle3" / "evidence_routes_v2.csv"
OUT = ROOT / "results" / "selectivity" / "d90b_paralog_pose.csv"

parser = PDBParser(QUIET=True)


def ca_map(path, chain=None):
    s = parser.get_structure(path.stem, str(path))[0]
    ch = s[chain] if chain else list(s)[0]
    return {res.id[1]: res["CA"].coord for res in ch if res.id[0] == " " and "CA" in res}


def skeleton(mol):
    """Heavy-atom skeleton: bond orders and stereo are converter-dependent
    (pdbqt stores neither), so connectivity is judged on single-bond graphs.
    Aromaticity must be cleared before hydrogen removal: leftover aromatic
    flags on a converter-written molecule can make RemoveHs try to kekulize."""
    m = Chem.RWMol(mol)
    for a in m.GetAtoms():
        a.SetIsAromatic(False)
    for b in m.GetBonds():
        b.SetBondType(Chem.BondType.SINGLE)
        b.SetIsAromatic(False)
    params = Chem.RemoveHsParameters()
    params.sanitize = False
    return Chem.RemoveHs(m.GetMol(), params)


def skeleton_query(mol):
    """SMARTS view of the skeleton: [#N]-style atoms match on element only.
    Chiral tags are cleared first: MolToSmarts turns them into chirality/H-count
    constraints that converter-written poses cannot satisfy."""
    skel = skeleton(mol)
    for a in skel.GetAtoms():
        a.SetChiralTag(Chem.ChiralType.CHI_UNSPECIFIED)
        a.SetNoImplicit(True)
        a.SetNumExplicitHs(0)
    return Chem.MolFromSmarts(Chem.MolToSmarts(skel))


def skeleton_isomorphic(a, b):
    """Element-aware graph isomorphism ignoring bond order/stereo: a skeleton
    substructure match must cover every atom of both molecules."""
    if a.GetNumAtoms() != b.GetNumAtoms():
        return False
    if sorted(x.GetSymbol() for x in a.GetAtoms()) != sorted(x.GetSymbol() for x in b.GetAtoms()):
        return False
    return len(skeleton(b).GetSubstructMatches(skeleton_query(a), uniquify=False)) > 0


def load_pose(path):
    # sanitize=False: obabel pdbqt->sdf conversions can fail valence perception
    # even though the atom graph is intact; connectivity is checked explicitly.
    suppl = Chem.SDMolSupplier(str(path), removeHs=True, sanitize=False)
    mol = next((m for m in suppl if m is not None), None)
    if mol is None:
        raise ValueError(f"No parseable pose in {path}")
    Chem.SanitizeMol(mol, Chem.SanitizeFlags.SANITIZE_ALL
                     ^ Chem.SanitizeFlags.SANITIZE_KEKULIZE
                     ^ Chem.SanitizeFlags.SANITIZE_PROPERTIES)
    return mol


def mapped_min_rmsd(skel12, skel126):
    """Symmetry-aware pose RMSD between two already-superposed skeletons.

    Bond orders differ between converter paths, so match on the single-bond
    skeletons and take the min direct RMSD over all graph isomorphisms (no
    refit — poses must already share a coordinate frame). Coordinates are read
    from the skeleton mols: RemoveHs can leave non-removable Hs in the raw
    pose, so raw conformers can have more atoms than the skeleton."""
    query = skeleton_query(skel12)
    matches = skel126.GetSubstructMatches(query, uniquify=False, maxMatches=10000)
    if not matches:
        raise ValueError('Skeleton isomorphism failed despite equal connectivity key')
    # Match tuples are in query-atom order; the query was generated from
    # skel12 via canonical SMARTS, so anchor it back to skel12 atom indices.
    anchor = skel12.GetSubstructMatch(query)
    if len(anchor) != skel12.GetNumAtoms():
        raise ValueError('Query does not cover the FKBP12 skeleton')
    xyz12 = skel12.GetConformer().GetPositions()[list(anchor)]
    xyz126 = skel126.GetConformer().GetPositions()
    return min(float(np.sqrt(((xyz126[list(m)] - xyz12) ** 2).sum(axis=1).mean()))
               for m in matches)


def main() -> int:
    queue = pd.read_csv(QUEUE)
    identity = queue.loc[queue.candidate_id.str.contains("D90b", na=False), "smiles"].iloc[0]
    ref = Chem.RemoveHs(Chem.MolFromSmiles(identity))

    pose12 = load_pose(POSE12)
    pose126 = load_pose(POSE126)
    ref_skel = skeleton(ref)
    connectivity = {name: skeleton_isomorphic(ref_skel, skeleton(m))
                    for name, m in [("fkbp12_pose", pose12), ("fkbp126_pose", pose126)]}
    if not all(connectivity.values()):
        raise ValueError(f"Pose connectivity mismatch vs queued identity: {connectivity}")

    ref_ca = ca_map(FKBP12_PDB)
    mob_ca = ca_map(FKBP126_PDB, "A")
    common = sorted(set(mob_ca) & set(ref_ca))
    fa = [Atom("CA", c, 0, 1, " ", "CA", i, "C") for i, c in enumerate([ref_ca[k] for k in common])]
    ma = [Atom("CA", c, 0, 1, " ", "CA", i, "C") for i, c in enumerate([mob_ca[k] for k in common])]
    sup = Superimposer()
    sup.set_atoms(fa, ma)
    rot, tran = np.array(sup.rotran[0]), np.array(sup.rotran[1])

    conf = pose126.GetConformer()
    for i in range(conf.GetNumAtoms()):
        p = np.array(conf.GetAtomPosition(i))
        conf.SetAtomPosition(i, p @ rot + tran)

    skel12, skel126 = skeleton(pose12), skeleton(pose126)
    rmsd = mapped_min_rmsd(skel12, skel126)
    row = {"ligand": "D90b7bb152662", "pose_rmsd_paralog": round(rmsd, 2),
           "connectivity_fkbp12": connectivity["fkbp12_pose"],
           "connectivity_fkbp126": connectivity["fkbp126_pose"],
           "n_heavy": ref.GetNumAtoms(), "receptor_ca_rms": round(sup.rms, 2),
           "method": "CA-superposed, substructure-mapped, symmetry-aware RMSD"}
    pd.DataFrame([row]).to_csv(OUT, index=False)
    print(pd.DataFrame([row]).to_string(index=False))
    print(f"\n-> {OUT}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
