"""Attach RF disagreement and evidence gaps to an immutable design batch.

Tree dispersion is not a calibrated confidence interval or binding probability.
"""
import argparse
import hashlib
import json
from pathlib import Path

import numpy as np
import pandas as pd
from rdkit import Chem
from rdkit.Chem.FilterCatalog import FilterCatalog, FilterCatalogParams

from score_molecules import FKBP12Scorer, _bitvect


def annotate(table, scorer):
    mols = [Chem.MolFromSmiles(s) for s in table.smiles]
    if not mols or any(m is None or not m.GetNumAtoms() for m in mols):
        raise ValueError("Nonempty valid molecule batch required")
    x = np.array([_bitvect(m) for m in mols])
    classifier = np.array([tree.predict_proba(x)[:, 1] for tree in scorer.clf.estimators_])
    regressor = np.array([tree.predict(x) for tree in scorer.reg.estimators_])
    out = table.copy()
    out["classifier_tree_sd"] = classifier.std(axis=0)
    out["regressor_tree_sd"] = regressor.std(axis=0)
    out["regressor_tree_q10"] = np.quantile(regressor, .1, axis=0)
    out["regressor_tree_q90"] = np.quantile(regressor, .9, axis=0)
    out["uncertainty_interpretation"] = "uncalibrated_tree_dispersion"
    catalog_params = FilterCatalogParams()
    catalog_params.AddCatalog(FilterCatalogParams.FilterCatalogs.BRENK)
    catalog = FilterCatalog(catalog_params)
    out["brenk_alerts"] = [";".join(sorted({entry.GetDescription() for entry in catalog.GetMatches(m)})) for m in mols]
    out["negative_design_status"] = "structural_alerts_only"
    for field in ("bmp_function", "calcineurin_risk", "fkbp12_6_selectivity",
                  "solubility", "logd", "permeability", "cyp_risk", "herg_risk"):
        out[field + "_status"] = "not_evaluated"
    out["acquisition_role"] = np.where(out.strict_pass, "strict_candidate_evaluation",
                                     np.where(out.exploration_pass, "exploratory_evaluation", "retain_rejection"))
    return out


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    if args.output.exists():
        raise FileExistsError(args.output)
    scorer = FKBP12Scorer()
    table = annotate(pd.read_csv(args.input), scorer)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    table.to_csv(args.output, index=False)
    metadata = {"input_sha256": hashlib.sha256(args.input.read_bytes()).hexdigest(),
                "training_id": scorer.clf.lumen_metadata_["training_id"],
                "count": len(table), "calibrated": False,
                "scope": "descriptive ensemble disagreement and structural warnings"}
    args.output.with_suffix(".manifest.json").write_text(json.dumps(metadata, indent=2) + "\n")
    print(json.dumps(metadata, indent=2))


if __name__ == "__main__":
    main()
