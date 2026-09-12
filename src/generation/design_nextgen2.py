"""Design cycle 2 (local, CPU, ML): rigid scaffold + polarity to cut logP.

GNINA showed the rigidified scaffolds (3-aryl direct 'aryl_CC' 6.85; 3-aryloxy 6.82) beat
R2 (6.70) with fewer rotatable bonds -- but they are lipophilic (aryl_CC logP 4.84). This
round keeps the WINNING rigid scaffolds and swaps in lower-logP / polar aryls (pyridyl,
cyano, methoxy) to pull logP down toward <=4 while holding potency + novelty. ML-scored;
GNINA validates the best next.
Out: results/phase2b/nextgen2_candidates.csv
"""
import sys
from pathlib import Path
import pandas as pd
from rdkit import Chem, RDLogger
from rdkit.Chem import Crippen, Descriptors
RDLogger.DisableLog("rdApp.*")
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT/"src"/"scoring"))
from score_molecules import FKBP12Scorer  # noqa

# lower-logP sulfonyl aryls
SULF={"Ph":"c1ccccc1","4CN":"c1ccc(C#N)cc1","4OMe":"c1ccc(OC)cc1","3py":"c1cccnc1",
      "4F":"c1ccc(F)cc1","3Cl":"c1cccc(Cl)c1","35diCl":"c1cc(Cl)cc(Cl)c1"}
# rigid 3-position groups, polar variants of the winning scaffolds
POS={"aryl_4F":"c2ccc(F)cc2","aryl_4CN":"c2ccc(C#N)cc2","aryl_3py":"c2cccnc2",
     "O-4F":"Oc2ccc(F)cc2","O-4CN":"Oc2ccc(C#N)cc2","O-3py":"Oc2cccnc2",
     "aryl_34diF":"c2ccc(F)c(F)c2","O-34diF":"Oc2ccc(F)c(F)c2"}

def build(s,p):
    m=Chem.MolFromSmiles(f"O=S(=O)({s})N1CCC[C@@H]({p})C1")
    return (Chem.MolToSmiles(m),m) if m else (None,None)

def main() -> int:
    (ROOT / "results" / "phase2b").mkdir(parents=True, exist_ok=True)
    rows=[]
    for sn,s in SULF.items():
        for pn,p in POS.items():
            smi,m=build(s,p)
            if smi: rows.append({"smiles":smi,"sulfonyl":sn,"pos":pn,
                                 "logP":round(Crippen.MolLogP(m),2),"rotB":Descriptors.NumRotatableBonds(m)})
    lib=pd.DataFrame(rows).drop_duplicates("smiles")
    df=FKBP12Scorer().score(lib.smiles.tolist()).merge(lib,on="smiles")
    df=df[df.valid]
    g=df[df.in_domain & (df.ad_tanimoto>=0.30)&(df.ad_tanimoto<=0.65)&(df.qed>=0.55)&(df.binder_prob>=0.40)&(df.mw>=250)&(df.mw<=500)].copy()
    g=g.sort_values("pred_pchembl",ascending=False)
    g.to_csv(ROOT/"results"/"phase2b"/"nextgen2_candidates.csv",index=False)
    print(f"gated {len(g)}/{len(df)} (aryl_CC ref: GNINA 6.85, logP 4.84, rotB 3)\n")
    win=g[(g.logP<=4.0)&(g.rotB<=4)&(g.pred_pchembl>=6.2)]
    print(f"RIGID (rotB<=4) + LOWER-logP (<=4.0) + potent (pred>=6.2) + novel/agreed: {len(win)}")
    c=["pred_pchembl","binder_prob","logP","rotB","qed","ad_tanimoto","sulfonyl","pos","smiles"]
    print(win[c].head(10).to_string(index=False) if len(win) else "(none — tradeoff too tight)")
    print("\nTop 8 overall by pred:")
    print(g[c].head(8).to_string(index=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
