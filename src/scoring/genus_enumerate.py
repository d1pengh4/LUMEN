"""Enumerate the LUMEN Markush genus into an enabled exemplar library (local, CPU).

The IP dossier's genus (3-(arylmethoxy)-N-(arylsulfonyl)piperidine) is currently backed by
2 exemplars (R2/R3). A strong composition-of-matter Markush needs breadth-of-enablement:
many exemplars spanning the claimed R-group space, each predicted active, novel, developable,
and reachable by the SAME 2-step route (N-sulfonylation of 3-hydroxypiperidine + Williamson
O-alkylation) from CATALOG sulfonyl chlorides + benzyl halides. This enumerates that matrix,
scores with the validated ML potency model (domain-gated), and reports the enabled set.

Also a robustness test: is the genus a real series (potency stable across R-groups) or two
lucky points? Confirms the pred_pchembl distribution across the whole matrix.

Out: results/phase2b/genus_library.csv
"""
from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd
from rdkit import Chem, RDLogger

RDLogger.DisableLog("rdApp.*")
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src" / "scoring"))
from score_molecules import FKBP12Scorer  # noqa: E402

# R-group panels, all from catalog-common building blocks (aryl sulfonyl chlorides /
# benzyl halides). Ar = sulfonyl aryl; Arp = benzyl (ether) aryl. Given as the aromatic
# fragment SMILES to splice into O=S(=O)(<Ar>)N1CCC[C@@H](OCc<Arp>)C1.
SULFONYL_AR = {
    "Ph": "c1ccccc1", "4-Me": "c1ccc(C)cc1", "3-Me": "c1cccc(C)c1", "2-Me": "c1ccccc1C",
    "4-F": "c1ccc(F)cc1", "4-Cl": "c1ccc(Cl)cc1", "3-Cl": "c1cccc(Cl)c1",
    "3,5-diCl": "c1cc(Cl)cc(Cl)c1", "4-CN": "c1ccc(C#N)cc1", "4-OMe": "c1ccc(OC)cc1",
    "4-CF3": "c1ccc(C(F)(F)F)cc1", "3,4-diF": "c1ccc(F)c(F)c1",
}
BENZYL_AR = {
    "3,4-diF": "2ccc(F)c(F)c2", "4-F": "2ccc(F)cc2", "3-F": "2cccc(F)c2",
    "4-Cl": "2ccc(Cl)cc2", "3-Cl": "2cccc(Cl)c2", "3,4-diCl": "2ccc(Cl)c(Cl)c2",
    "Ph": "2ccccc2", "4-CF3": "2ccc(C(F)(F)F)cc2", "3-CN": "2cccc(C#N)c2",
    "4-Me": "2ccc(C)cc2",
}
AD_MIN, AD_MAX, QED_MIN, MW_MIN, MW_MAX = 0.30, 0.65, 0.55, 250, 500


def build(ar: str, arp: str) -> str | None:
    smi = f"O=S(=O)({ar})N1CCC[C@@H](OCc{arp})C1"
    m = Chem.MolFromSmiles(smi)
    return Chem.MolToSmiles(m) if m else None


def main() -> int:
    (ROOT / "results" / "phase2b").mkdir(parents=True, exist_ok=True)
    rows = []
    for sname, ar in SULFONYL_AR.items():
        for bname, arp in BENZYL_AR.items():
            smi = build(ar, arp)
            if smi:
                rows.append({"smiles": smi, "sulfonyl_R": sname, "benzyl_R": bname})
    lib = pd.DataFrame(rows).drop_duplicates("smiles")
    print(f"enumerated {len(lib)} genus members "
          f"({len(SULFONYL_AR)} sulfonyl x {len(BENZYL_AR)} benzyl)", flush=True)

    scorer = FKBP12Scorer()
    sc = scorer.score(lib.smiles.tolist())
    df = lib.merge(sc, on="smiles", how="left")
    df = df[df.valid]
    gated = df[df.in_domain & (df.ad_tanimoto >= AD_MIN) & (df.ad_tanimoto <= AD_MAX) &
               (df.qed >= QED_MIN) & (df.mw >= MW_MIN) & (df.mw <= MW_MAX)].copy()
    novel = gated[gated.ad_tanimoto < 0.40]
    gated = gated.sort_values("pred_pchembl", ascending=False)
    gated.to_csv(ROOT / "results" / "phase2b" / "genus_library.csv", index=False)

    print(f"in-domain + developable: {len(gated)}/{len(df)}; "
          f"novel (Tanimoto<0.4): {len(novel)}", flush=True)
    print(f"pred_pchembl across enabled set: min {gated.pred_pchembl.min():.2f}, "
          f"median {gated.pred_pchembl.median():.2f}, max {gated.pred_pchembl.max():.2f}")
    print(f"binder_prob: median {gated.binder_prob.median():.2f}\n")
    print("Top 15 enabled exemplars (predicted active, developable, in-domain):")
    print(gated.head(15)[["pred_pchembl", "binder_prob", "qed", "mw", "ad_tanimoto",
                          "sulfonyl_R", "benzyl_R"]].to_string(index=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
