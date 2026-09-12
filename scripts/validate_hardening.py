"""Read local snapshots and validate a staged model pair without replacing results.

Run in the lumen environment: python scripts/validate_hardening.py STAGED_MODELS OUTPUT
"""
import argparse
import contextlib
import hashlib
import importlib.util
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from rdkit import Chem
from sklearn.metrics import roc_auc_score

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src/scoring"))
from score_molecules import FKBP12Scorer, _bitvect
from developability_panel import profile
from synth_feasibility import analyze


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("models", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=False)
    old, new = FKBP12Scorer(), FKBP12Scorer(args.models)
    ligands = pd.read_csv(ROOT / "data/processed/fkbp12_ligands.csv")
    candidates = pd.read_csv(ROOT / "results/phase2b/nextgen2_candidates.csv")
    smiles = ligands.canonical_smiles.tolist() + candidates.smiles.tolist()
    x = np.array([_bitvect(Chem.MolFromSmiles(s)) for s in smiles])
    changes = {"classifier": float(np.max(np.abs(old.clf.predict_proba(x) - new.clf.predict_proba(x)))),
               "regressor": float(np.max(np.abs(old.reg.predict(x) - new.reg.predict(x))))}
    enrich = pd.read_csv(ROOT / "data/processed/enrichment_set.csv")
    xe = np.array([_bitvect(Chem.MolFromSmiles(s)) for s in enrich.smiles])
    canonical = lambda s: Chem.MolToSmiles(Chem.MolFromSmiles(s), isomericSmiles=False)
    overlap = set(map(canonical, enrich.smiles)) & set(map(canonical, new.clf.lumen_metadata_["reference_smiles"]))
    scores = new.score(candidates.smiles.tolist())
    scores.to_csv(args.output / "candidates.csv", index=False)
    pd.DataFrame([profile(s) for s in scores.smiles]).to_csv(args.output / "developability.csv", index=False)
    pd.DataFrame([analyze(s) for s in scores.smiles]).to_csv(args.output / "synthesis.csv", index=False)
    assert scores.valid.all() and len(scores) == len(candidates)
    assert not new.score(["", None, "*", "CC.O", "invalid"]).valid.any()
    assert list(new.score([]).columns) == list(scores.columns)
    libraries = {}
    for name in ("design_nextgen", "design_nextgen2", "design_rigidified", "design_ketoamide"):
        spec = importlib.util.spec_from_file_location(name, ROOT / f"src/generation/{name}.py")
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        module.ROOT = args.output / name
        module.FKBP12Scorer = lambda: new
        with (args.output / f"{name}.log").open("w") as log, contextlib.redirect_stdout(log):
            assert module.main() == 0
        libraries[name] = {p.name: len(pd.read_csv(p)) for p in module.ROOT.rglob("*.csv")}
    report = {"molecules_compared": len(smiles), "max_prediction_change": changes,
              "classifier_heldout_structure_overlap": len(overlap),
              "external_auc": float(roc_auc_score(enrich.label, new.clf.predict_proba(xe)[:, 1])),
              "cycle2_in_domain": int(scores.in_domain.sum()), "libraries": libraries,
              "model_sha256": {p.name: hashlib.sha256(p.read_bytes()).hexdigest()
                               for p in args.models.glob("*.joblib")},
              "scope": "Engineering and local triage validation; no biological validation"}
    assert not overlap and changes["regressor"] < 1e-10
    (args.output / "report.json").write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
