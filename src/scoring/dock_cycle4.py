"""Dock the cycle-4 ketoamide cap-representatives into FKBP12 and emit poses as SDF,
so the non-immunosuppression + selectivity-handle scorecards can run on them ahead
of (and independently of) the GNINA gate. smina pose only (docking SCORE ranks
weakly, ROC-AUC 0.455 -- affinity comes from the separate GNINA step); this is for
the geometry analyses.

Reuses the receptor/box from dock_benchmark.py (results/phase1/docking/receptor.pdbqt,
box centred on the 1FKF FK506). Reads candidates from the frozen cycle-4 queue CSV.
Runs in `lumen-dock` env (smina + openbabel).

Out: results/selectivity/dock_cycle4/<candidate_id>_dock.sdf + receptor.pdb copy
"""
from __future__ import annotations

import csv
import re
import sys
from pathlib import Path

from local_tools import executable, run_tool

ROOT = Path(__file__).resolve().parents[2]
OBABEL, SMINA = executable("obabel"), executable("smina")
RECEPTOR = ROOT / "results" / "phase1" / "docking" / "receptor.pdbqt"
SRC_PDB = ROOT / "data" / "raw" / "structures" / "1FKF.pdb"
QUEUE = ROOT / "results" / "design" / "2026-09-12-cycle4" / "gnina_queue_cycle4.csv"
OUTDIR = ROOT / "results" / "selectivity" / "dock_cycle4"
BOX = 24.0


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
    rec_pdb = OUTDIR / "receptor.pdb"
    rec_pdb.write_text("\n".join(l for l in SRC_PDB.read_text().splitlines()
                                 if l.startswith("ATOM")) + "\n")
    cx, cy, cz = box_center()
    with QUEUE.open() as fh:
        cands = [(r["candidate_id"], r["smiles"]) for r in csv.DictReader(fh)]
    for name, smi in cands:
        lig = OUTDIR / f"{name}.pdbqt"
        try:
            run_tool([OBABEL, f"-:{smi}", "-O", str(lig), "--gen3d", "-p", "7.4"])
        except Exception:
            print(f"[{name}] obabel gen3d FAILED", flush=True)
            continue
        docked = OUTDIR / f"{name}_docked.pdbqt"
        try:
            run_tool([SMINA, "-r", str(RECEPTOR), "-l", str(lig),
                      "--center_x", str(cx), "--center_y", str(cy), "--center_z", str(cz),
                      "--size_x", str(BOX), "--size_y", str(BOX), "--size_z", str(BOX),
                      "--exhaustiveness", "8", "--seed", "42", "--cpu", "4",
                      "-o", str(docked)])
        except Exception:
            print(f"[{name}] smina FAILED", flush=True)
            continue
        m = re.search(r"minimizedAffinity\s+(-?\d+\.\d+)", docked.read_text())
        score = float(m.group(1)) if m else None
        sdf = OUTDIR / f"{name}_dock.sdf"
        run_tool([OBABEL, str(docked), "-O", str(sdf), "-f", "1", "-l", "1"])
        print(f"[{name}] dock_score {score}  -> {sdf.name}", flush=True)
    print(f"[done] poses in {OUTDIR}", flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
