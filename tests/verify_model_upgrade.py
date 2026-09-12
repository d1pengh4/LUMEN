"""Compare saved RF pairs before adopting an applicability-domain migration.

Usage: python tests/verify_model_upgrade.py OLD_MODELS NEW_MODELS OUTPUT_DIR
Uses local ligand and cycle-2 CSVs; never trains or replaces a model.
"""
import argparse
import hashlib
import json
import sys
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from rdkit import Chem, DataStructs

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src/scoring"))
from score_molecules import AD_THRESHOLD, FKBP12Scorer, _bitvect


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("old_models", type=Path)
    parser.add_argument("new_models", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    scorer = FKBP12Scorer(args.new_models)
    ligands = pd.read_csv(ROOT / "data/processed/fkbp12_ligands.csv")
    candidates = pd.read_csv(ROOT / "results/phase2b/nextgen2_candidates.csv")
    smiles = ligands.canonical_smiles.tolist() + candidates.smiles.tolist()
    fps = [_bitvect(Chem.MolFromSmiles(s)) for s in smiles]
    x = np.array(fps)
    changes, hashes = {}, {}
    for name, new in (("classifier", scorer.clf), ("regressor", scorer.reg)):
        filename = f"fkbp12_rf_{name}.joblib"
        old = joblib.load(args.old_models / filename)
        before = old.predict_proba(x) if name == "classifier" else old.predict(x)
        after = new.predict_proba(x) if name == "classifier" else new.predict(x)
        changes[name] = float(np.max(np.abs(before - after)))
        hashes[name] = {
            label: hashlib.sha256((directory / filename).read_bytes()).hexdigest()
            for label, directory in (("old", args.old_models), ("new", args.new_models))
        }
    old_domain = [max(DataStructs.BulkTanimotoSimilarity(f, scorer.ref_fps)) >= AD_THRESHOLD
                  for f in fps]
    new_domain = [min(max(DataStructs.BulkTanimotoSimilarity(f, scorer.binder_fps)),
                      max(DataStructs.BulkTanimotoSimilarity(f, scorer.potency_fps)))
                  >= AD_THRESHOLD for f in fps]
    report = {
        "molecules_checked": len(smiles), "max_prediction_change": changes,
        "classifier_references": len(scorer.binder_fps),
        "regressor_references": len(scorer.potency_fps),
        "known_references": len(scorer.ref_fps),
        "old_in_domain": sum(old_domain), "new_in_domain": sum(new_domain),
        "hashes": hashes,
        "gate_pass": all(v < 1e-10 for v in changes.values())
                     and not any(new and not old for old, new in zip(old_domain, new_domain)),
    }
    args.output.mkdir(parents=True, exist_ok=True)
    scorer.score(candidates.smiles.tolist()).to_csv(args.output / "candidates.csv", index=False)
    (args.output / "verification.json").write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps(report, indent=2))
    return 0 if report["gate_pass"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
