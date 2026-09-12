"""Next-gen multi-objective design round (local, CPU, ML only — light).

Synthesizes every lesson so far into ONE composite objective, to fix R2's two real
weaknesses (logP 4.64 too lipophilic; marginal MD pose from a flexible linker) WITHOUT
losing potency / novelty / makeability:
  maximize  potency (ML pred_pchembl)  s.t.
    in-domain (0.30<=Tanimoto<=0.65), novel (<0.40), developable (QED>=0.55),
    model agreement (binder_prob>=0.40), LOWER logP (target <=3.5), and FEWER
    rotatable bonds (rigidity, for pose retention).
Design moves to cut logP vs R2: swap lipophilic 3,5-diCl-phenyl / difluorobenzyl for
polar/heteroaryl sulfonyls (pyridyl, cyano, methoxy, sulfonamide) and less-halogenated,
optionally rigidified 3-substituents. Composite score ranks the Pareto-best.

Out: results/phase2b/nextgen_candidates.csv  (GNINA+MD+retro validate the top ones next)
"""
from __future__ import annotations
import sys
from pathlib import Path
import pandas as pd
from rdkit import Chem, RDLogger
from rdkit.Chem import Crippen, Descriptors
RDLogger.DisableLog("rdApp.*")
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src" / "scoring"))
from score_molecules import FKBP12Scorer  # noqa: E402

# lower-lipophilicity sulfonyl aryls (add N / polar to pull logP down vs 3,5-diCl)
SULF = {
    "3-pyridyl":  "c1cccnc1",       "4-pyridyl": "c1ccncc1",
    "4-CN-Ph":    "c1ccc(C#N)cc1",  "4-OMe-Ph":  "c1ccc(OC)cc1",
    "Ph":         "c1ccccc1",       "4-F-Ph":    "c1ccc(F)cc1",
    "3-CN-Ph":    "c1cccc(C#N)c1",  "6-Me-pyr3":"c1cc(C)ncc1",
    "35diCl-Ph":  "c1cc(Cl)cc(Cl)c1",  # R2's group, kept as the lipophilic reference
}
# 3-position linkers to a (less-halogenated / polar) aryl, rigidity varied
LINKERS = {
    "OCH2-4F":    "OCc2ccc(F)cc2",      # mono-F benzyl (less lipophilic than diF)
    "OCH2-4CN":   "OCc2ccc(C#N)cc2",    # polar
    "OCH2-3py":   "OCc2cccnc2",         # pyridylmethyl (polar, N)
    "O-4F":       "Oc2ccc(F)cc2",       # aryloxy (rigid, -1 rot bond)
    "aryl-4F":    "c2ccc(F)cc2",        # 3-aryl direct (rigid)
    "OCH2-34diF": "OCc2ccc(F)c(F)c2",   # R2's group (reference)
}
TARGET_LOGP, QED_MIN, BP_MIN = 3.5, 0.55, 0.40


def build(s, lk):
    smi = f"O=S(=O)({s})N1CCC[C@@H]({lk})C1"
    m = Chem.MolFromSmiles(smi)
    return (Chem.MolToSmiles(m), m) if m else (None, None)


def main() -> int:
    (ROOT / "results" / "phase2b").mkdir(parents=True, exist_ok=True)
    rows = []
    for sn, s in SULF.items():
        for ln, lk in LINKERS.items():
            smi, m = build(s, lk)
            if smi:
                rows.append({"smiles": smi, "sulfonyl": sn, "linker": ln,
                             "logP": round(Crippen.MolLogP(m), 2),
                             "rotB": Descriptors.NumRotatableBonds(m)})
    lib = pd.DataFrame(rows).drop_duplicates("smiles")
    sc = FKBP12Scorer().score(lib.smiles.tolist())
    df = lib.merge(sc, on="smiles", how="left")
    df = df[df.valid]
    # hard gates
    g = df[df.in_domain & (df.ad_tanimoto >= 0.30) & (df.ad_tanimoto <= 0.65) & (df.qed >= QED_MIN) &
           (df.binder_prob >= BP_MIN) & (df.mw >= 250) & (df.mw <= 500)].copy()
    # composite: potency, penalize logP over target, reward rigidity, reward novelty
    g["composite"] = (g.pred_pchembl
                      - 0.6 * (g.logP - TARGET_LOGP).clip(lower=0)
                      - 0.08 * g.rotB
                      + 0.5 * (0.40 - g.ad_tanimoto).clip(lower=0))   # more-novel bonus
    g = g.sort_values("composite", ascending=False)
    g.to_csv(ROOT / "results" / "phase2b" / "nextgen_candidates.csv", index=False)
    r2 = 6.38
    print(f"enumerated {len(df)} -> gated (novel/developable/model-agreed) {len(g)}")
    print(f"(reference R2: pred {r2}, logP 4.64, rotB 5)\n")
    cols = ["composite", "pred_pchembl", "binder_prob", "logP", "rotB", "qed",
            "ad_tanimoto", "sulfonyl", "linker", "smiles"]
    print("Top 12 by composite (potency + low logP + rigidity + novelty):")
    print(g[cols].head(12).to_string(index=False))
    low = g[(g.logP <= 3.5) & (g.pred_pchembl >= 6.2)]
    print(f"\ncandidates BOTH low-logP (<=3.5) AND pred>=6.2 (fix R2's lipophilicity): {len(low)}")
    if len(low):
        print(low[["pred_pchembl","logP","rotB","binder_prob","sulfonyl","linker","smiles"]].head(6).to_string(index=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
