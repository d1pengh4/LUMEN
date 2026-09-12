"""Unified FKBP12 scoring interface for candidate molecules (the function the
generation phase will call).

For each molecule returns:
  binder_prob   : P(FKBP-pocket binder) [classifier]. NOTE: this detects the
                  FKBP-family pocket-binder chemotype, NOT FKBP12 specificity
                  (it scores FKBP5 ligands ~0.79). Use for triage vs random
                  molecules, not as a selectivity signal. (verification 2026-06-28)
  pred_pchembl  : predicted FKBP12 potency (pChEMBL)          [regressor]
  ad_tanimoto   : max ECFP4 Tanimoto to known ligands at training time (novelty)
  binder_ad_tanimoto, potency_ad_tanimoto: similarity to each model's references
  in_domain     : BOTH model-specific similarities >= AD_THRESHOLD
  qed, mw       : RDKit drug-likeness

Deliberately does NOT emit a selectivity score: the selectivity panel showed
ligand-based selectivity is not predictable here (see selectivity-panel log).
Structural geometry supplies selectivity hypotheses; experimental counter-screens
are required to establish selectivity.

CLI: python score_molecules.py <smiles.csv|->  (column 'smiles')  > scored.csv
"""
from __future__ import annotations

import sys
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from rdkit import Chem, DataStructs, RDLogger
from rdkit.Chem import Descriptors, QED, rdFingerprintGenerator

RDLogger.DisableLog("rdApp.*")
ROOT = Path(__file__).resolve().parents[2]
MODELS = ROOT / "models"
AD_THRESHOLD = 0.30  # below this, model is extrapolating -> untrusted
_FP = rdFingerprintGenerator.GetMorganGenerator(radius=2, fpSize=2048)


def _bitvect(mol):
    return _FP.GetFingerprint(mol)


class FKBP12Scorer:
    def __init__(self, models_dir: Path = MODELS):
        self.clf = joblib.load(models_dir / "fkbp12_rf_classifier.joblib")
        self.reg = joblib.load(models_dir / "fkbp12_rf_regressor.joblib")
        cm = getattr(self.clf, "lumen_metadata_", {})
        rm = getattr(self.reg, "lumen_metadata_", {})
        if (cm.get("schema_version") != 1 or rm.get("schema_version") != 1
                or not cm.get("training_id")
                or cm["training_id"] != rm.get("training_id")
                or not cm.get("source_sha256")
                or cm.get("source_sha256") != rm.get("source_sha256")):
            raise ValueError("Missing or mismatched model provenance. Retrain the pair with "
                             "src/scoring/train_affinity_model.py.")
        self.ref_fps = self._references(rm.get("known_smiles", []))
        self.binder_fps = self._references(cm.get("reference_smiles", []))
        self.potency_fps = self._references(rm.get("reference_smiles", []))

    @staticmethod
    def _references(smiles):
        mols = [Chem.MolFromSmiles(s) for s in smiles]
        if not mols or any(m is None for m in mols):
            raise ValueError("Model has empty or invalid applicability-domain references.")
        return [_bitvect(m) for m in mols]

    def score(self, smiles: list[str]) -> pd.DataFrame:
        out = []
        for s in smiles:
            mol = Chem.MolFromSmiles(s) if isinstance(s, str) and s.strip() else None
            if (mol is None or not mol.GetNumAtoms()
                    or len(Chem.GetMolFrags(mol)) != 1
                    or any(a.GetAtomicNum() == 0 for a in mol.GetAtoms())):
                out.append({"smiles": s, "valid": False})
                continue
            bv = _bitvect(mol)
            x = np.array(bv).reshape(1, -1)
            ad = max(DataStructs.BulkTanimotoSimilarity(bv, self.ref_fps))
            binder_ad = max(DataStructs.BulkTanimotoSimilarity(bv, self.binder_fps))
            potency_ad = max(DataStructs.BulkTanimotoSimilarity(bv, self.potency_fps))
            out.append({
                "smiles": Chem.MolToSmiles(mol), "valid": True,
                "binder_prob": round(float(self.clf.predict_proba(x)[0, 1]), 3),
                "pred_pchembl": round(float(self.reg.predict(x)[0]), 2),
                "ad_tanimoto": round(float(ad), 3),
                "binder_ad_tanimoto": round(float(binder_ad), 3),
                "potency_ad_tanimoto": round(float(potency_ad), 3),
                "in_domain": bool(min(binder_ad, potency_ad) >= AD_THRESHOLD),
                "qed": round(QED.qed(mol), 3),
                "mw": round(Descriptors.MolWt(mol), 1),
            })
        columns = ["smiles", "valid", "binder_prob", "pred_pchembl", "ad_tanimoto",
                   "binder_ad_tanimoto", "potency_ad_tanimoto", "in_domain", "qed", "mw"]
        result = pd.DataFrame(out, columns=columns)
        for field in ("valid", "in_domain"):
            result[field] = pd.Series([bool(row.get(field, False)) for row in out], dtype=bool)
        return result


def main() -> int:
    src = sys.argv[1] if len(sys.argv) > 1 else "-"
    df = pd.read_csv(sys.stdin if src == "-" else src)
    col = "smiles" if "smiles" in df.columns else "canonical_smiles"
    scored = FKBP12Scorer().score(df[col].tolist())
    scored.to_csv(sys.stdout, index=False)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
