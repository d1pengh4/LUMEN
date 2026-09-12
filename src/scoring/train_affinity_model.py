"""Train + HONESTLY validate ML scorers for FKBP12 to replace the uninformative
docking score (enrichment ROC-AUC 0.455).

Two models:
  (1) Binder triage classifier  : known FKBP12 ligands vs random drug-like ChEMBL.
  (2) Potency regressor          : pChEMBL among the 725 binders.

Validation includes two split strategies; neither establishes clinical validity:
  - random-split AND scaffold-split CV (scaffold split = generalization to new chemotypes)
  - external test on the held-out enrichment set (same protocol as docking)
  - similarity audit (max Tanimoto of enrichment actives/decoys to train positives)
    to expose whether the enrichment test is "easy".

Leakage control: enrichment molecules are excluded from classifier training.
The potency regressor is assessed by scaffold CV, not this binary enrichment test.
Known limitation (documented, not hidden): selectivity (calcineurin, FKBP12.6) is
NOT modeled here; predictions outside the applicability domain are unreliable.

Output: models/fkbp12_rf_classifier.joblib, models/fkbp12_rf_regressor.joblib
"""
from __future__ import annotations

import hashlib
import argparse
import json
import random
import uuid
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
import requests
from rdkit import Chem, DataStructs, RDLogger
from rdkit.Chem import rdFingerprintGenerator
from rdkit.Chem.Scaffolds import MurckoScaffold
from scipy.stats import spearmanr
from sklearn.ensemble import RandomForestClassifier, RandomForestRegressor
from sklearn.metrics import mean_absolute_error, r2_score, roc_auc_score
from sklearn.model_selection import GroupKFold, StratifiedKFold, cross_val_predict, cross_val_score

RDLogger.DisableLog("rdApp.*")
random.seed(42)

ROOT = Path(__file__).resolve().parents[2]
PROC = ROOT / "data" / "processed"
MODELS = ROOT / "models"
BASE = "https://www.ebi.ac.uk/chembl/api/data"
N_NEG = 1200
_FP = rdFingerprintGenerator.GetMorganGenerator(radius=2, fpSize=2048)


def fp(s):
    m = Chem.MolFromSmiles(s) if isinstance(s, str) else None
    return _FP.GetFingerprint(m) if m else None


def arr(s):
    f = fp(s)
    return np.array(f) if f is not None else None


def scaffold(s):
    m = Chem.MolFromSmiles(s)
    try:
        return MurckoScaffold.MurckoScaffoldSmiles(mol=m) or s
    except Exception:
        return s


def featurize(smiles):
    X, keep = [], []
    for i, s in enumerate(smiles):
        v = arr(s)
        if v is not None:
            X.append(v); keep.append(i)
    return np.array(X), keep


def fetch_negatives(exclude: set[str]) -> pd.DataFrame:
    cache = PROC / "chembl_negatives.csv"
    if cache.exists():
        return pd.read_csv(cache)[lambda d: ~d.name.isin(exclude)]
    rows, seen = [], set()
    for off in random.sample(range(0, 400000), 60):
        r = requests.get(f"{BASE}/molecule.json", timeout=60, params={
            "molecule_properties__full_mwt__gte": 250, "molecule_properties__full_mwt__lte": 550,
            "molecule_properties__qed_weighted__gte": 0.4, "limit": 50, "offset": off})
        if r.status_code != 200:
            continue
        for m in r.json()["molecules"]:
            cid = m["molecule_chembl_id"]
            smi = (m.get("molecule_structures") or {}).get("canonical_smiles")
            if smi and cid not in seen and cid not in exclude and Chem.MolFromSmiles(smi):
                seen.add(cid); rows.append({"name": cid, "smiles": smi})
        if len(rows) >= N_NEG:
            break
    df = pd.DataFrame(rows).drop_duplicates("smiles").head(N_NEG)
    df.to_csv(cache, index=False)
    return df


def grp_ids(smiles):
    g = [scaffold(s) for s in smiles]
    u = {s: i for i, s in enumerate(sorted(set(g)))}  # sorted -> deterministic folds
    return np.array([u[s] for s in g])


def identity(smiles):
    mol = Chem.MolFromSmiles(smiles)
    if mol is None or not mol.GetNumAtoms():
        raise ValueError("Invalid training molecule")
    # The ECFP model does not encode chirality: hold out that identity together.
    return Chem.MolToSmiles(mol, isomericSmiles=False)


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-dir", type=Path, default=MODELS)
    parser.add_argument("--allow-mixed-endpoints", action="store_true")
    args = parser.parse_args(argv)
    output_dir = args.output_dir
    output_dir.mkdir(parents=True, exist_ok=True)
    training_id = uuid.uuid4().hex
    source_sha256 = hashlib.sha256((PROC / "fkbp12_ligands.csv").read_bytes()).hexdigest()
    enrich = pd.read_csv(PROC / "enrichment_set.csv")
    held = set(enrich.name)
    allpos = pd.read_csv(PROC / "fkbp12_ligands.csv")
    if allpos.empty or not np.isfinite(allpos.pchembl_value).all():
        raise ValueError("Empty or nonfinite potency training data")
    if set(enrich.label) != {0, 1}:
        raise ValueError("Enrichment set must contain both binary classes")
    held_structures = set(enrich.smiles.map(identity))
    pos = allpos[~allpos.molecule_chembl_id.isin(held)
                 & ~allpos.canonical_smiles.map(identity).isin(held_structures)]
    neg = fetch_negatives(exclude=set(allpos.molecule_chembl_id) | held)

    excluded_structures = set(allpos.canonical_smiles.map(identity)) | held_structures
    neg = neg[~neg.smiles.map(identity).isin(excluded_structures)].copy()
    neg = neg.loc[~neg.smiles.map(identity).duplicated()]

    # ---------- (1) Binder triage classifier ----------
    Xp, kp = featurize(pos.canonical_smiles.tolist())
    Xn, kn = featurize(neg.smiles.tolist())
    Xc = np.vstack([Xp, Xn]); yc = np.array([1] * len(Xp) + [0] * len(Xn))
    gc = grp_ids(list(pos.canonical_smiles.iloc[kp]) + list(neg.smiles.iloc[kn]))
    clf = RandomForestClassifier(n_estimators=400, class_weight="balanced", n_jobs=-1, random_state=42)
    print(f"[classifier] positives={len(Xp)} negatives={len(Xn)}")
    print(f"  random-split   CV ROC-AUC: {cross_val_score(clf, Xc, yc, cv=StratifiedKFold(5, shuffle=True, random_state=42), scoring='roc_auc', n_jobs=-1).mean():.3f}")
    print(f"  scaffold-split CV ROC-AUC: {cross_val_score(clf, Xc, yc, cv=GroupKFold(5), groups=gc, scoring='roc_auc', n_jobs=-1).mean():.3f}")
    clf.fit(Xc, yc)
    clf.lumen_metadata_ = {
        "schema_version": 1, "training_id": training_id,
        "source_sha256": source_sha256,
        "reference_smiles": pos.canonical_smiles.iloc[kp].tolist(),
    }

    # external test on held-out enrichment set
    Xe, ke = featurize(enrich.smiles.tolist()); ye = enrich.label.values[ke]
    pe = clf.predict_proba(Xe)[:, 1]
    print(f"  external enrichment ROC-AUC: {roc_auc_score(ye, pe):.3f}  (docking was 0.455)")

    # similarity audit: is the enrichment test easy?
    pos_fps = [fp(s) for s in pos.canonical_smiles if fp(s) is not None]
    sim = lambda s: max(DataStructs.BulkTanimotoSimilarity(fp(s), pos_fps)) if fp(s) else np.nan
    ma = enrich[enrich.label == 1].smiles.map(sim).median()
    md = enrich[enrich.label == 0].smiles.map(sim).median()
    print(f"  similarity audit: actives median Tanimoto {ma:.2f} vs decoys {md:.2f} "
          f"-> {'EASY test (actives are analogues)' if ma - md > 0.3 else 'balanced'}")

    # ---------- (2) Potency regressor (the hard, useful task) ----------
    # Ki/Kd are direct binding measurements. Do not mix cellular EC50/IC50 into
    # the same quantitative target when enough direct data are available.
    if "direct_binding" not in allpos and not args.allow_mixed_endpoints:
        raise ValueError("Missing direct_binding metadata; refresh data or explicitly allow mixed endpoints")
    if "direct_binding" in allpos and not allpos.direct_binding.isin([True, False]).all():
        raise ValueError("Invalid direct_binding flags")
    regdata = allpos[allpos.direct_binding.astype(bool)].copy() if "direct_binding" in allpos else allpos
    if len(regdata) < 100 and not args.allow_mixed_endpoints:
        raise ValueError("Fewer than 100 direct-binding ligands; mixed endpoints require explicit opt-in")
    if len(regdata) < 100:
        print(f"\n[warning] only {len(regdata)} direct-binding ligands; using all endpoints")
        regdata = allpos
    Xr, kr = featurize(regdata.canonical_smiles.tolist())
    yr = regdata.pchembl_value.values[kr]
    gr = grp_ids(list(regdata.canonical_smiles.iloc[kr]))
    reg = RandomForestRegressor(n_estimators=400, n_jobs=-1, random_state=42)
    pred = cross_val_predict(reg, Xr, yr, cv=GroupKFold(5), groups=gr, n_jobs=-1)
    print(f"\n[potency regressor] n={len(yr)} (direct Ki/Kd preferred; scaffold-split CV)")
    print(f"  Spearman rho: {spearmanr(yr, pred).correlation:.3f}")
    print(f"  R2: {r2_score(yr, pred):.3f}   MAE: {mean_absolute_error(yr, pred):.2f} log units")
    reg.fit(Xr, yr)
    reg.lumen_metadata_ = {
        "schema_version": 1, "training_id": training_id,
        "source_sha256": source_sha256,
        "reference_smiles": regdata.canonical_smiles.iloc[kr].tolist(),
        "known_smiles": allpos.canonical_smiles.tolist(),
    }
    # Publish only after both fits and validation have completed. A mismatched
    # pair after an interrupted replacement is rejected by FKBP12Scorer.
    for model, name in ((clf, "classifier"), (reg, "regressor")):
        dest = output_dir / f"fkbp12_rf_{name}.joblib"
        temporary = dest.with_suffix(".joblib.tmp")
        joblib.dump(model, temporary)
        temporary.replace(dest)

    metrics = {"training_id": training_id, "source_sha256": source_sha256,
               "scaffold_spearman": float(spearmanr(yr, pred).correlation),
               "scaffold_r2": float(r2_score(yr, pred)),
               "scaffold_mae": float(mean_absolute_error(yr, pred)),
               "reference_count": len(yr), "mixed_endpoints_allowed": args.allow_mixed_endpoints}
    (output_dir / "training_metrics.json").write_text(json.dumps(metrics, indent=2) + "\n")
    print(f"\nSaved models to {output_dir}. NOTE: no selectivity model yet (calcineurin/FKBP12.6);"
          " apply an applicability-domain (Tanimoto) gate before trusting de novo predictions.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
