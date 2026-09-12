"""Collect FKBP12 (human FKBP1A, CHEMBL1902) binding ligands from ChEMBL.

Produces an assay-level table plus a cleaned, deduplicated molecule table with
RDKit descriptors -- the training/benchmark set for the affinity model and a source
of real chemical matter for validating the de novo pipeline.

Output: data/processed/fkbp12_activities.csv, fkbp12_ligands.csv (+ .summary.json)
See docs/target-dossier-FKBP12.md.
"""
from __future__ import annotations

import json
import math
from pathlib import Path

import pandas as pd
import requests
from rdkit import Chem, RDLogger
from rdkit.Chem import Descriptors, QED

RDLogger.DisableLog("rdApp.*")

TARGET = "CHEMBL1902"  # human FKBP1A, single protein
BASE = "https://www.ebi.ac.uk/chembl/api/data"
OUT = Path(__file__).resolve().parents[2] / "data" / "processed"
KEEP_TYPES = {"Ki", "Kd", "IC50", "EC50"}
DIRECT_BINDING_TYPES = {"Ki", "Kd"}


def fetch_activities(target: str) -> list[dict]:
    """Page through all activities with a pChEMBL value for the target."""
    rows, url = [], f"{BASE}/activity.json"
    params = {"target_chembl_id": target, "pchembl_value__isnull": "false", "limit": 1000}
    while True:
        r = requests.get(url, params=params, timeout=60)
        r.raise_for_status()
        data = r.json()
        rows.extend(data["activities"])
        nxt = data["page_meta"]["next"]
        if not nxt:
            break
        url, params = "https://www.ebi.ac.uk" + nxt, None  # next already has query string
    return rows


def clean_activities(rows: list[dict]) -> pd.DataFrame:
    recs = []
    for a in rows:
        smi = a.get("canonical_smiles")
        pchembl = a.get("pchembl_value")
        if not smi or pchembl is None or a.get("standard_type") not in KEEP_TYPES:
            continue
        if a.get("standard_relation") not in (None, "="):
            continue
        try:
            pchembl = float(pchembl)
        except (ValueError, TypeError):
            continue
        if not math.isfinite(pchembl):
            continue
        mol = Chem.MolFromSmiles(smi)
        if mol is None or mol.GetNumAtoms() == 0:
            continue
        recs.append({
            "molecule_chembl_id": a["molecule_chembl_id"],
            "canonical_smiles": Chem.MolToSmiles(mol),
            "standard_type": a["standard_type"],
            "pchembl_value": float(pchembl),
            "activity_id": a.get("activity_id"),
            "standard_relation": a.get("standard_relation"),
            "data_validity_comment": a.get("data_validity_comment"),
            "assay_chembl_id": a.get("assay_chembl_id"),
            "assay_type": a.get("assay_type"),
            "target_organism": a.get("target_organism"),
            "relationship_type": a.get("relationship_type"),
            "confidence_score": a.get("confidence_score"),
            "direct_binding": a["standard_type"] in DIRECT_BINDING_TYPES,
            "mw": round(Descriptors.MolWt(mol), 1),
            "logp": round(Descriptors.MolLogP(mol), 2),
            "hbd": Descriptors.NumHDonors(mol),
            "hba": Descriptors.NumHAcceptors(mol),
            "tpsa": round(Descriptors.TPSA(mol), 1),
            "rotatable_bonds": Descriptors.NumRotatableBonds(mol),
            "qed": round(QED.qed(mol), 3),
        })
    df = pd.DataFrame(recs)
    if df.empty:
        return df
    # Repeated retrieval of the same activity must not count as replication.
    identified = df[df.activity_id.notna()].drop_duplicates("activity_id")
    return pd.concat([identified, df[df.activity_id.isna()]], ignore_index=True)


def aggregate_ligands(activities: pd.DataFrame) -> pd.DataFrame:
    """Aggregate repeated measurements without selecting an optimistic maximum."""
    if activities.empty:
        raise ValueError("Cannot aggregate an empty activity table")
    descriptors = ["mw", "logp", "hbd", "hba", "tpsa", "rotatable_bonds", "qed"]
    records = []
    for smiles, group in activities.groupby("canonical_smiles", sort=False):
        direct = group[group.direct_binding]
        preferred = direct if not direct.empty else group
        row = preferred.iloc[0]
        records.append({
            "molecule_chembl_id": row.molecule_chembl_id,
            "canonical_smiles": smiles,
            "standard_type": "mixed" if preferred.standard_type.nunique() > 1
                             else preferred.standard_type.iloc[0],
            "pchembl_value": round(float(preferred.pchembl_value.median()), 3),
            "pchembl_std": round(float(preferred.pchembl_value.std(ddof=0)), 3),
            "n_measurements": int(len(preferred)),
            "direct_binding": bool(not direct.empty),
            **{name: row[name] for name in descriptors},
        })
    return pd.DataFrame(records).sort_values("pchembl_value", ascending=False).reset_index(drop=True)


def main() -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    print(f"Fetching activities for {TARGET} ...")
    rows = fetch_activities(TARGET)
    print(f"  {len(rows)} raw activity records")
    activities = clean_activities(rows)
    if activities.empty:
        print("No usable ligands.")
        return 1
    activities.to_csv(OUT / "fkbp12_activities.csv", index=False)
    df = aggregate_ligands(activities)
    csv = OUT / "fkbp12_ligands.csv"
    df.to_csv(csv, index=False)

    summary = {
        "target": TARGET,
        "n_unique_ligands": len(df),
        "n_activity_records": len(activities),
        "n_direct_binding_ligands": int(df.direct_binding.sum()),
        "pchembl": {"min": df.pchembl_value.min(), "max": df.pchembl_value.max(),
                    "median": round(df.pchembl_value.median(), 2)},
        "by_type": activities.standard_type.value_counts().to_dict(),
        "lipinski_pass": int(((df.mw <= 500) & (df.logp <= 5) &
                              (df.hbd <= 5) & (df.hba <= 10)).sum()),
        "qed_median": round(df.qed.median(), 3),
    }
    (OUT / "fkbp12_ligands.summary.json").write_text(json.dumps(summary, indent=2))
    print(f"\nWrote {len(df)} unique ligands -> {csv}")
    print(json.dumps(summary, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
