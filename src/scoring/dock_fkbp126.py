"""Counter-dock the cycle-4 candidates into FKBP12.6 (P68106), the selectivity
paralog. FKBP12 vs FKBP12.6 differ at only 2 pocket residues (Trp59->Phe,
Ile90->Val); every prior analysis says ligands do NOT discriminate. This docks the
same molecules into the FKBP12.6 pocket so the pose/score can be compared
against the FKBP12 dock (results/selectivity/dock_cycle4): a structural
plausibility check on the selectivity hypothesis, not a selectivity score
(contact reliance does not establish DeltaDeltaG; FEP/experiment remain needed).

Receptor = 1C9H chain A (FKBP12.6 + rapamycin, 2.0 A X-ray; residue numbering
matches FKBP12: Phe59, Val90 verified). Box centred on the co-crystallized
rapamycin (RAP A 108). Controls: FK506 native pose + historical leads L1-L3.
smina pose only -- cross-receptor score deltas are weak evidence; interpret with
the recorded caveats. Runs in `lumen-dock` env (smina + openbabel).

Out: results/selectivity/dock_fkbp126/<name>_dock.sdf + dock_scores_fkbp126.csv
"""
from __future__ import annotations

import csv
import re
import sys
from pathlib import Path

from local_tools import executable, run_tool

ROOT = Path(__file__).resolve().parents[2]
OBABEL, SMINA = executable("obabel"), executable("smina")
SRC_PDB = ROOT / "data" / "raw" / "structures" / "1C9H.pdb"
QUEUE = ROOT / "results" / "design" / "2026-09-12-cycle4" / "gnina_queue_cycle4.csv"
LEADS = ROOT / "results" / "phase2b" / "FINAL_leads.csv"
FK506_PDBQT = ROOT / "results" / "phase1" / "docking" / "fk506_native.pdbqt"
OUTDIR = ROOT / "results" / "selectivity" / "dock_fkbp126"
BOX = 24.0
LIGAND_RESNAME = "RAP"


def box_center():
    xs = ys = zs = n = 0
    for l in SRC_PDB.read_text().splitlines():
        if l.startswith("HETATM") and l[17:20].strip() == LIGAND_RESNAME:
            xs += float(l[30:38]); ys += float(l[38:46]); zs += float(l[46:54]); n += 1
    if not n:
        raise ValueError("No rapamycin atoms for docking box")
    return xs / n, ys / n, zs / n


def dock_one(name, lig_pdbqt, receptor_pdbqt, center, scores):
    docked = OUTDIR / f"{name}_docked.pdbqt"
    run_tool([SMINA, "-r", str(receptor_pdbqt), "-l", str(lig_pdbqt),
              "--center_x", str(center[0]), "--center_y", str(center[1]),
              "--center_z", str(center[2]),
              "--size_x", str(BOX), "--size_y", str(BOX), "--size_z", str(BOX),
              "--exhaustiveness", "8", "--seed", "42", "--cpu", "4",
              "-o", str(docked)])
    m = re.search(r"minimizedAffinity\s+(-?\d+\.\d+)", docked.read_text())
    scores[name] = float(m.group(1)) if m else None
    sdf = OUTDIR / f"{name}_dock.sdf"
    run_tool([OBABEL, str(docked), "-O", str(sdf), "-f", "1", "-l", "1"])
    print(f"[{name}] fkbp12.6 dock_score {scores[name]}  -> {sdf.name}", flush=True)


def main() -> int:
    OUTDIR.mkdir(parents=True, exist_ok=True)
    protein = OUTDIR / "receptor.pdb"
    protein.write_text("\n".join(l for l in SRC_PDB.read_text().splitlines()
                                 if l.startswith("ATOM") and l[21] == "A") + "\n")
    receptor_pdbqt = OUTDIR / "receptor.pdbqt"
    run_tool([OBABEL, str(protein), "-O", str(receptor_pdbqt), "-xr", "-p", "7.4"])
    center = box_center()
    scores: dict[str, float | None] = {}

    # control: FK506 native pose re-docked into the paralog
    dock_one("FK506", FK506_PDBQT, receptor_pdbqt, center, scores)

    queue = list(csv.DictReader(QUEUE.open()))
    leads = list(csv.DictReader(LEADS.open()))[:3]
    todo = [(r["candidate_id"], r["smiles"]) for r in queue]
    todo += [(f"L{i+1}", r["smiles"]) for i, r in enumerate(leads)]
    for name, smi in todo:
        lig = OUTDIR / f"{name}.pdbqt"
        try:
            run_tool([OBABEL, f"-:{smi}", "-O", str(lig), "--gen3d", "-p", "7.4"])
            dock_one(name, lig, receptor_pdbqt, center, scores)
        except Exception:
            print(f"[{name}] FAILED", flush=True)
            continue
    with (OUTDIR / "dock_scores_fkbp126.csv").open("w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["ligand", "fkbp126_dock_score"])
        for name in scores:
            w.writerow([name, scores[name]])
    print(f"[done] {len(scores)} poses in {OUTDIR}", flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
