"""Lead optimization: rigidified analogs of R2 to fix its marginal MD pose stability.

R2 (O=S(=O)(c1cc(Cl)cc(Cl)c1)N1CCC[C@@H](OCc2ccc(F)c(F)c2)C1) is GNINA-validated (6.70)
but its 1 ns MD is marginal (RMSD mean 2.90 / max 4.30) -- it stays in the pocket but does
not hold the docked pose like L1-L3. The likely culprit is the flexible -O-CH2-Ar ether
linker (2 rotatable bonds) letting the aryl swing. This enumerates conformationally
pre-organized analogs that KEEP the makeable N-sulfonyl-3-oxy/3-C-piperidine class:
  - 3-aryloxy: drop the benzylic CH2 (O directly on aryl) -> 1 fewer rotatable bond
  - 3-aryl (direct C-C): rigid biaryl-type, makeable by cross-coupling
  - ortho-substituted benzyl: hinder the benzylic rotation
  - ring-size / substituent variants on the same chassis
ML-score (potency proxy + developability + novelty + rotatable-bond count) to pick the best
pre-organized, still-novel, still-developable analogs. GNINA + MD (GPU) judge stability next.

Out: results/phase2b/rigidified_analogs.csv
"""
from __future__ import annotations
import sys
from pathlib import Path

import pandas as pd
from rdkit import Chem, RDLogger
from rdkit.Chem import Descriptors

RDLogger.DisableLog("rdApp.*")
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src" / "scoring"))
from score_molecules import FKBP12Scorer  # noqa: E402

# sulfonyl aryls that were best in the genus (3,5-diCl was R2; phenyl = R3; 4-CN scored high)
SULF = {"35diCl": "c1cc(Cl)cc(Cl)c1", "Ph": "c1ccccc1", "4CN": "c1ccc(C#N)cc1"}
# rigidified 3-position linkers to the difluoroaryl (Ar' = 3,4-difluorophenyl), by decreasing flexibility
# {name: template with {S}=sulfonyl aryl}, each defines the 3-substituent
ANALOGS = {
    "R2_ref_OCH2":     "O=S(=O)({S})N1CCC[C@@H](OCc2ccc(F)c(F)c2)C1",   # reference (2 rot bonds)
    "aryloxy_O":       "O=S(=O)({S})N1CCC[C@@H](Oc2ccc(F)c(F)c2)C1",     # 3-aryloxy: -1 rot bond
    "aryl_CC":         "O=S(=O)({S})N1CCC[C@@H](c2ccc(F)c(F)c2)C1",      # 3-aryl direct: rigid
    "orthoF_benzyl":   "O=S(=O)({S})N1CCC[C@@H](OCc2c(F)cc(F)cc2)C1",    # ortho-F hinders rotation
    "benzyl_25diF":    "O=S(=O)({S})N1CCC[C@@H](OCc2cc(F)ccc2F)C1",      # 2,5-diF benzyl
    "carbonyl_link":   "O=S(=O)({S})N1CCC[C@@H](C(=O)c2ccc(F)c(F)c2)C1", # 3-aroyl (rigid, planar)
}
AD_MIN, AD_MAX, QED_MIN = 0.30, 0.65, 0.50


def build(tmpl, s):
    smi = tmpl.format(S=s)
    m = Chem.MolFromSmiles(smi)
    return (Chem.MolToSmiles(m), m) if m else (None, None)


def main() -> int:
    (ROOT / "results" / "phase2b").mkdir(parents=True, exist_ok=True)
    rows = []
    for aname, tmpl in ANALOGS.items():
        for sname, s in SULF.items():
            smi, m = build(tmpl, s)
            if smi:
                rows.append({"smiles": smi, "linker": aname, "sulfonyl": sname,
                             "rot_bonds": Descriptors.NumRotatableBonds(m)})
    lib = pd.DataFrame(rows).drop_duplicates("smiles")
    scorer = FKBP12Scorer()
    sc = scorer.score(lib.smiles.tolist())
    df = lib.merge(sc, on="smiles", how="left")
    df = df[df.valid]
    df = df[df.in_domain & (df.ad_tanimoto >= AD_MIN) & (df.ad_tanimoto <= AD_MAX) & (df.qed >= QED_MIN)]
    df = df.sort_values(["pred_pchembl"], ascending=False)
    df.to_csv(ROOT / "results" / "phase2b" / "rigidified_analogs.csv", index=False)

    ref = df[df.linker == "R2_ref_OCH2"]
    ref_rot = int(ref.rot_bonds.iloc[0]) if len(ref) else None
    print(f"analogs (developable, in-domain): {len(df)}; R2 reference rot_bonds = {ref_rot}\n")
    cols = ["pred_pchembl", "binder_prob", "qed", "rot_bonds", "ad_tanimoto", "linker", "sulfonyl", "smiles"]
    print("Rigidified analogs, best pred first (fewer rot_bonds = more pre-organized):")
    print(df[cols].to_string(index=False))
    print("\nNote: ML predicts potency, NOT pose stability. The pre-organized analogs with")
    print("pred >= R2 and fewer rotatable bonds are the GNINA+MD candidates for the next round.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
