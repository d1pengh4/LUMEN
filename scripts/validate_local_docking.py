"""Exercise installed Open Babel and smina; this is not a binding benchmark."""
import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src/scoring"))
import dock_benchmark as docking


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    work = args.output.resolve()
    work.mkdir(parents=True, exist_ok=False)
    docking.WORK = work
    docking.prep_receptor()
    ligand = docking.smiles_to_pdbqt("CCO", "ethanol")
    if ligand is None:
        raise RuntimeError("Ligand preparation failed")
    score = docking.dock(ligand, *docking.box_center(), "ethanol")
    if score is None:
        raise RuntimeError("Docking produced no parseable score")
    result = {"smiles": "CCO", "dock_score": score,
              "scope": "toolchain smoke only; ethanol is not a positive binding control"}
    (work / "report.json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
