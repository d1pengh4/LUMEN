"""Developability / ADMET-proxy comparison of the leads vs known drugs (local, CPU).

Extends developability_panel.py with the full structural-alert set (PAINS + Brenk + NIH),
lead-likeness, and — crucially for the startup case — a side-by-side against the reference
drugs FK506 (immunosuppressant) and GPI-1046 (non-immunosuppressive FKBP12 ligand). Answers:
is our makeable lead R2 at least as developable as the known FKBP12 chemistry? All RULE-BASED
RDKit proxies (honest — not trained ADMET models; hERG/CYP/solubility need dedicated tools).

Out: results/phase2b/developability_compare.csv
"""
from __future__ import annotations
import os, sys
from pathlib import Path
from rdkit import Chem, RDConfig, RDLogger
from rdkit.Chem import Crippen, Descriptors, QED, rdMolDescriptors
from rdkit.Chem.FilterCatalog import FilterCatalog, FilterCatalogParams
sys.path.append(os.path.join(RDConfig.RDContribDir, "SA_Score"))
import sascorer  # noqa: E402
import pandas as pd  # noqa: E402
RDLogger.DisableLog("rdApp.*")

def cat(*names):
    p = FilterCatalogParams()
    for n in names:
        p.AddCatalog(getattr(FilterCatalogParams.FilterCatalogs, n))
    return FilterCatalog(p)
PAINS, BRENK, NIH = cat("PAINS"), cat("BRENK"), cat("NIH")

MOLS = {
    "R2 (lead)":        "O=S(=O)(c1cc(Cl)cc(Cl)c1)N1CCC[C@@H](OCc2ccc(F)c(F)c2)C1",
    "R3":               "O=S(=O)(c1ccccc1)N1CCC[C@@H](OCc2ccc(F)c(F)c2)C1",
    "aryl_CC (rigid)":  "O=S(=O)(c1cc(Cl)cc(Cl)c1)N1CCC[C@@H](c2ccc(F)c(F)c2)C1",
    "aryloxy_O (rigid)":"O=S(=O)(c1cc(Cl)cc(Cl)c1)N1CCC[C@@H](Oc2ccc(F)c(F)c2)C1",
    "4-CN (backup)":    "N#Cc1ccc(S(=O)(=O)N2CCC[C@@H](OCc3ccc(F)c(F)c3)C2)cc1",
    "L1 (potent/hard)": "CC(C)(C)C(=O)C(=O)N1CCCCC1N1CCCC1N1CCC[C@H]1CC(N)=O",
    "FK506 (drug)":     "CC1CCC2CC(C(=CC=CC=CC(CC(C(=O)C(C(C(=CC(C(=O)CC(OC(=O)C3CCCCN3C(=O)C(=O)C1(O2)O)C(C)CC4CCC(C(C4)OC)O)C)C)O)OC)C)C)C)OC",
    "GPI-1046 (ref)":   "O=C(OCC1CCCN1C(=O)C(=O)C1CCCCC1)C1=CC=CN=C1",
}
LIMITS = "Lipinski MW<=500 logP<=5 HBD<=5 HBA<=10 ; Veber rotB<=10 TPSA<=140 ; lead-like MW<=350 logP<=3"

def profile(smi):
    m = Chem.MolFromSmiles(smi)
    if not m: return None
    mw, logp = Descriptors.MolWt(m), Crippen.MolLogP(m)
    hbd, hba = rdMolDescriptors.CalcNumHBD(m), rdMolDescriptors.CalcNumHBA(m)
    tpsa, rotb = rdMolDescriptors.CalcTPSA(m), rdMolDescriptors.CalcNumRotatableBonds(m)
    lip = sum([mw<=500, logp<=5, hbd<=5, hba<=10])
    veber = tpsa<=140 and rotb<=10
    leadlike = mw<=350 and logp<=3 and hbd<=3
    return {
        "MW": round(mw,1), "logP": round(logp,2), "HBD": hbd, "HBA": hba,
        "TPSA": round(tpsa,1), "rotB": rotb, "Fsp3": round(rdMolDescriptors.CalcFractionCSP3(m),2),
        "QED": round(QED.qed(m),2), "SA": round(sascorer.calculateScore(m),2),
        "Lipinski/4": lip, "Veber": "ok" if veber else "FAIL",
        "leadlike": "yes" if leadlike else "no",
        "PAINS": "-" if not PAINS.HasMatch(m) else "ALERT",
        "Brenk": 0 if not BRENK.HasMatch(m) else len(BRENK.GetMatches(m)),
        "NIH": 0 if not NIH.HasMatch(m) else len(NIH.GetMatches(m)),
    }

def main() -> int:
    rows = []
    for name, smi in MOLS.items():
        p = profile(smi)
        if p: p["name"] = name; rows.append(p)
    df = pd.DataFrame(rows).set_index("name")
    df.to_csv(Path(__file__).resolve().parents[2] / "results" / "phase2b" / "developability_compare.csv")
    print("Rule-based developability proxies (RDKit; hERG/CYP/solubility need dedicated tools)")
    print("Rules:", LIMITS, "\n")
    cols = ["MW","logP","HBD","HBA","TPSA","rotB","Fsp3","QED","SA","Lipinski/4","Veber","leadlike","PAINS","Brenk","NIH"]
    print(df[cols].to_string())
    print("\nReading: compare our leads to FK506 (bulky macrolide) and GPI-1046 (small non-immuno).")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
