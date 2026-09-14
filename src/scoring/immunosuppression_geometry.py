"""Non-immunosuppression-by-design structural scorecard (local, CPU).

The whole LUMEN thesis is "activate BMP like FK506 but WITHOUT immunosuppression."
Immunosuppression = the FKBP12-bound ligand's effector region protrudes out of the
pocket and recruits calcineurin (the 1TCO ternary complex). FK506 does this; the
non-immunosuppressive ligand GPI-1046 (1F40) does not. Those two crystal ligands are a
built-in positive/negative benchmark.

Method (identical treatment for every ligand, so it is fair):
  1. Reference frame = 1TCO ternary complex; calcineurin body = chains A+B, FKBP12 = C.
  2. Superpose each source structure's FKBP12 CA atoms onto 1TCO chain C, apply that
     transform to the ligand, then measure the ligand's reach toward calcineurin:
       - min heavy-atom distance to calcineurin (A+B)
       - # ligand heavy atoms within 6 A of calcineurin  (effector-arm engagement)
       - min distance to FKBP12 40s-loop residues 32-45 (the design rule surface)
  Benchmarks: FK506 (1FKF, immunosuppressive) vs GPI-1046 (1F40, non-immuno). Leads
  L1-L3 = FKBP12 receptor (results/selectivity/dock/receptor.pdb) + docked SDF poses.

Honest scope: n=2 crystallographic anchors, so this is a structural plausibility
argument (does a lead pattern like the safe ligand or the immunosuppressant?), NOT a
validated predictor. Geometry only -- no learned selectivity score (cf. score_molecules).

Out: results/selectivity/immunosuppression_geometry.csv
"""
from __future__ import annotations

from pathlib import Path

import numpy as np
from Bio.PDB import PDBParser, Superimposer
from rdkit import Chem

ROOT = Path(__file__).resolve().parents[2]
RAW = ROOT / "data" / "raw" / "structures"
DOCK = ROOT / "results" / "selectivity" / "dock"
CONTACT = 6.0          # A, "effector-arm engages calcineurin"
LOOP40S = set(range(32, 46))   # FKBP12 40s loop (calcineurin-recruiting)

parser = PDBParser(QUIET=True)


def ca_map(chain):
    return {res.id[1]: res["CA"].coord for res in chain if res.id[0] == " " and "CA" in res}


def superpose_transform(mobile_chain, ref_ca: dict):
    """Return (rot, tran) mapping mobile FKBP12 CA frame onto the 1TCO chain-C frame."""
    mob = ca_map(mobile_chain)
    common = sorted(set(mob) & set(ref_ca))
    if len(common) < 3:
        raise ValueError("Insufficient matching CA atoms for structural alignment")
    fixed = [ref_ca[i] for i in common]
    moving = [mob[i] for i in common]
    sup = Superimposer()
    # Superimposer needs Atom objects; use coordinates via a tiny shim
    from Bio.PDB.Atom import Atom
    fa = [Atom("CA", c, 0, 1, " ", "CA", i, "C") for i, c in enumerate(fixed)]
    ma = [Atom("CA", c, 0, 1, " ", "CA", i, "C") for i, c in enumerate(moving)]
    sup.set_atoms(fa, ma)
    return np.array(sup.rotran[0]), np.array(sup.rotran[1]), sup.rms, len(common)


def apply(coords: np.ndarray, rot, tran) -> np.ndarray:
    return coords @ rot + tran


def ligand_coords_from_pdb(struct, resname: str) -> np.ndarray:
    pts = [a.coord for a in struct.get_atoms()
           if a.get_parent().resname == resname and a.element != "H"]
    return np.array(pts)


def ligand_coords_from_sdf(path: Path) -> np.ndarray:
    m = Chem.MolFromMolFile(str(path), removeHs=True)
    conf = m.GetConformer()
    return np.array([list(conf.GetAtomPosition(i)) for i in range(m.GetNumAtoms())])


def metrics(lig_xyz: np.ndarray, cna_xyz: np.ndarray, loop_xyz: np.ndarray) -> dict:
    d_cna = np.linalg.norm(lig_xyz[:, None, :] - cna_xyz[None, :, :], axis=2)
    d_loop = np.linalg.norm(lig_xyz[:, None, :] - loop_xyz[None, :, :], axis=2)
    n_eng = int((d_cna.min(axis=1) < CONTACT).sum())
    return {
        "min_dist_calcineurin": round(float(d_cna.min()), 2),
        "atoms_within_6A_calcineurin": n_eng,
        "frac_atoms_engaging": round(n_eng / len(lig_xyz), 2),
        "n_heavy": len(lig_xyz),
        "min_dist_40s_loop": round(float(d_loop.min()), 2),
    }


def main() -> int:
    # --- reference frame: 1TCO ternary ---
    tco = parser.get_structure("1tco", RAW / "1TCO.pdb")[0]
    ref_ca = ca_map(tco["C"])                                  # FKBP12 in ternary
    cna_xyz = np.array([a.coord for ch in ("A", "B") for a in tco[ch].get_atoms()
                        if a.element not in ("H",) and a.get_parent().id[0] == " "])
    loop_xyz = np.array([a.coord for res in tco["C"]
                         if res.id[1] in LOOP40S for a in res if a.element != "H"])

    rows = []

    def add(label, struct_path, chain_id, lig_getter):
        s = parser.get_structure(label, struct_path)[0]
        rot, tran, rms, n = superpose_transform(s[chain_id], ref_ca)
        lig = apply(lig_getter(s), rot, tran)
        m = metrics(lig, cna_xyz, loop_xyz)
        m.update(ligand=label, align_rms=round(rms, 2), align_n=n)
        rows.append(m)
        print(f"[{label:10s}] align RMS {rms:.2f} ({n} CA)  "
              f"min->calcineurin {m['min_dist_calcineurin']:.1f} A  "
              f"atoms<6A {m['atoms_within_6A_calcineurin']}  "
              f"min->40s {m['min_dist_40s_loop']:.1f} A", flush=True)

    # benchmarks
    add("FK506",    RAW / "1FKF.pdb", "A", lambda s: ligand_coords_from_pdb(s, "FK5"))
    add("GPI-1046", RAW / "1F40.pdb", "A", lambda s: ligand_coords_from_pdb(s, "GPI"))
    # optional: <dock_dir> <lead1,lead2,...> <out.csv> to score arbitrary poses
    import sys
    extra_dir = Path(sys.argv[1]) if len(sys.argv) > 1 else None
    extra_leads = sys.argv[2].split(",") if len(sys.argv) > 2 else []
    extra_out = Path(sys.argv[3]) if len(sys.argv) > 3 else None

    # leads (same FKBP12 receptor, different docked SDF ligand)
    for lead in ("L1", "L2", "L3"):
        add(lead, DOCK / "receptor.pdb", "A",
            lambda s, l=lead: ligand_coords_from_sdf(DOCK / f"{l}_dock.sdf"))
    # routable-screen candidates (docked into 1FKF, results/selectivity/dock_routable/)
    ROUT = ROOT / "results" / "selectivity" / "dock_routable"
    if (ROUT / "receptor.pdb").exists():
        for r in ("R1", "R2", "R3"):
            if (ROUT / f"{r}_dock.sdf").exists():
                add(r, ROUT / "receptor.pdb", "A",
                    lambda s, rr=r: ligand_coords_from_sdf(ROUT / f"{rr}_dock.sdf"))
    if extra_dir is not None:
        for lead in extra_leads:
            sdf = extra_dir / f"{lead}_dock.sdf"
            if sdf.exists():
                add(lead, extra_dir / "receptor.pdb", "A",
                    lambda s, l=lead, p=sdf: ligand_coords_from_sdf(p))

    import pandas as pd
    df = pd.DataFrame(rows)[["ligand", "min_dist_calcineurin",
                             "atoms_within_6A_calcineurin", "frac_atoms_engaging",
                             "n_heavy", "min_dist_40s_loop", "align_rms", "align_n"]]
    out = extra_out if extra_out is not None else \
        ROOT / "results" / "selectivity" / "immunosuppression_geometry.csv"
    df.to_csv(out, index=False)
    print(f"\n[done] -> {out}\n")
    print(df.to_string(index=False))
    fk, gpi = df[df.ligand == "FK506"].iloc[0], df[df.ligand == "GPI-1046"].iloc[0]
    print(f"\nBenchmark spread (min dist to calcineurin): "
          f"FK506 {fk.min_dist_calcineurin} A  vs  GPI-1046 {gpi.min_dist_calcineurin} A")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
