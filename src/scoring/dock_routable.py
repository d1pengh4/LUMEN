"""Dock the top routable-screen candidates into FKBP12 and emit poses as SDF, so the
non-immunosuppression + selectivity-handle scorecards can run on them (they currently
only read the fixed L1-L3 poses). smina pose only (docking SCORE ranks weakly, ROC-AUC
0.455 -- affinity comes from the separate GNINA step); this is for the geometry analyses.

Reuses the receptor/box from dock_benchmark.py (results/phase1/docking/receptor.pdbqt,
box centred on the 1FKF FK506). Runs in `lumen-dock` env (smina + openbabel).

Out: results/selectivity/dock_routable/R{n}_dock.sdf + receptor.pdb copy
"""
from __future__ import annotations

import re
import shutil
import subprocess
from local_tools import executable, run_tool
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DOCKBIN = Path("/usr/local/Caskroom/miniforge/base/envs/lumen-dock/bin")
OBABEL, SMINA = executable("obabel"), executable("smina")
RECEPTOR = ROOT / "results" / "phase1" / "docking" / "receptor.pdbqt"
SRC_PDB = ROOT / "data" / "raw" / "structures" / "1FKF.pdb"
OUTDIR = ROOT / "results" / "selectivity" / "dock_routable"
BOX = 24.0

# top routable candidates (pred_pchembl order) from retro_screen_routable.csv
CANDS = [
    ("R1", "CC(C)(C)C(=O)C(=O)N1CCC[C@H]1c1cccc(-c2ccc(Cl)nc2)c1"),      # pred 7.02
    ("R2", "O=S(=O)(c1cc(Cl)cc(Cl)c1)N1CCC[C@@H](OCc2ccc(F)c(F)c2)C1"),  # pred 6.38 (model-agreed)
    ("R3", "O=S(=O)(c1ccccc1)N1CCC[C@@H](OCc2ccc(F)c(F)c2)C1"),          # pred 6.24
]


def sh(cmd):
    return run_tool(cmd)


def box_center():
    xs = ys = zs = n = 0
    for l in SRC_PDB.read_text().splitlines():
        if l.startswith("HETATM") and l[17:20].strip() == "FK5":
            xs += float(l[30:38]); ys += float(l[38:46]); zs += float(l[46:54]); n += 1
    if not n:
        raise ValueError("No reference ligand atoms for docking box")
    return xs / n, ys / n, zs / n


def main() -> int:
    OUTDIR.mkdir(parents=True, exist_ok=True)
    # receptor as PDB (ATOM records) for the scorecards
    rec_pdb = OUTDIR / "receptor.pdb"
    rec_pdb.write_text("\n".join(l for l in SRC_PDB.read_text().splitlines()
                                 if l.startswith("ATOM")) + "\n")
    cx, cy, cz = box_center()
    for name, smi in CANDS:
        lig = OUTDIR / f"{name}.pdbqt"
        if sh([OBABEL, f"-:{smi}", "-O", str(lig), "--gen3d", "-p", "7.4"]).returncode != 0:
            print(f"[{name}] obabel gen3d FAILED", flush=True); continue
        docked = OUTDIR / f"{name}_docked.pdbqt"
        r = sh([SMINA, "-r", str(RECEPTOR), "-l", str(lig),
                "--center_x", str(cx), "--center_y", str(cy), "--center_z", str(cz),
                "--size_x", str(BOX), "--size_y", str(BOX), "--size_z", str(BOX),
                "--exhaustiveness", "8", "--seed", "42", "--cpu", "4",
                "-o", str(docked)])
        if r.returncode != 0:
            print(f"[{name}] smina FAILED", flush=True); continue
        m = re.search(r"minimizedAffinity\s+(-?\d+\.\d+)", docked.read_text())
        score = float(m.group(1)) if m else None
        # convert best pose to SDF for the scorecards
        sdf = OUTDIR / f"{name}_dock.sdf"
        sh([OBABEL, str(docked), "-O", str(sdf), "-f", "1", "-l", "1"])
        print(f"[{name}] dock_score {score}  -> {sdf.name}", flush=True)
    print(f"[done] poses in {OUTDIR}", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
