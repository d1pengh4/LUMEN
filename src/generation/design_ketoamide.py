"""Focused design cycle: the makeable, potent, non-immunosuppressive FKBP12 pharmacophore
(proline/pipecolate alpha-ketoamide) -- to close the potency gap technically (local, CPU).

Rationale (from the known-binder analysis): the highest-potency FKBP12 ligands (pchembl
8.2-9.3) fall in two classes -- (1) bicyclic lactam sulfonamides = our L1-L3 (potent,
UNmakeable) and (2) proline/pipecolate alpha-ketoamides (potent AND makeable; this is the
SLF / GPI-1046 chemotype -- and GPI-1046 is our non-immunosuppressive template). Our
routable genus (monocyclic aryl-sulfonyl-3-arylmethoxy-piperidine) is neither, hence its
pred caps ~6.4 with weak model agreement. This enumerates class (2): a proline/pipecolate
alpha-ketoamide core with makeable acyl caps and a C2 amide arm to novel aryls, then scores
(requiring BOTH models to agree), developability/domain-gates, and keeps novel members.
Standard chemistry (alpha-ketoamide + amide couplings) -> expected routable; the top hits
are AiZynth-checked separately.

Out: results/phase2b/ketoamide_library.csv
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

# acyl cap R on R-C(=O)C(=O)N< (alpha-ketoamide); catalog acyl sources
ACYL = {"tBu": "CC(C)(C)", "tAmyl": "CCC(C)(C)", "cyclopentyl": "C1CCCC1",
        "cyclohexyl": "C1CCCCC1", "1Me-cyclopentyl": "CC1(", }  # last handled specially
# ring: proline (5) or pipecolate (6), C2 bears the amide arm
RINGS = {"proline": ("N1CCC[C@H]1", ), "pipecolate": ("N1CCCC[C@H]1", )}
# C2 amide arm: -C(=O)NH-linker-Aryl (novel aryls with halogen/CN/OMe)
ARM = {
    "NHCH2-34diFPh": "C(=O)NCc1ccc(F)c(F)c1",
    "NHCH2CH2-Ph": "C(=O)NCCc1ccccc1",
    "NHCH2-4CNPh": "C(=O)NCc1ccc(C#N)cc1",
    "NHCH2-35diClPh": "C(=O)NCc1cc(Cl)cc(Cl)c1",
    "NH-4Fbenzyl-oxy": "C(=O)NCc1ccc(OC)cc1",
    "NHCH2-3pyridyl": "C(=O)NCc1cccnc1",
    "NHCH2CH2-morph": "C(=O)NCCN1CCOCC1",
}
AD_MIN, AD_MAX, QED_MIN, MW_MIN, MW_MAX, BINDER_MIN = 0.30, 0.65, 0.55, 250, 520, 0.50


def acyl_smiles(name, frag):
    return "CC1(C)CCCC1" if name == "1Me-cyclopentyl" else frag  # keep simple; drop special


def build(acyl_frag, ring, arm) -> str | None:
    # R-C(=O)C(=O)-<ring N ... C2>-arm
    smi = f"{acyl_frag}C(=O)C(=O){ring}{arm}"
    m = Chem.MolFromSmiles(smi)
    return Chem.MolToSmiles(m) if m else None


def main() -> int:
    rows = []
    for aname, afrag in ACYL.items():
        if aname == "1Me-cyclopentyl":
            afrag = "CC1(C)CCCC1"    # 1-methylcyclopentyl as the acyl carbon's substituent
        for rname, (ring,) in RINGS.items():
            for arname, arm in ARM.items():
                smi = build(afrag, ring, arm)
                if smi:
                    rows.append({"smiles": smi, "acyl": aname, "ring": rname, "arm": arname})
    lib = pd.DataFrame(rows).drop_duplicates("smiles")
    print(f"enumerated {len(lib)} alpha-ketoamide members", flush=True)

    scorer = FKBP12Scorer()
    sc = scorer.score(lib.smiles.tolist())
    df = lib.merge(sc, on="smiles", how="left")
    df = df[df.valid]
    gated = df[(df.ad_tanimoto >= AD_MIN) & (df.ad_tanimoto <= AD_MAX) &
               (df.qed >= QED_MIN) & (df.mw >= MW_MIN) & (df.mw <= MW_MAX) &
               (df.binder_prob >= BINDER_MIN)].copy()   # require model AGREEMENT
    gated = gated.sort_values("pred_pchembl", ascending=False)
    gated.to_csv(ROOT / "results" / "phase2b" / "ketoamide_library.csv", index=False)

    novel = gated[gated.ad_tanimoto < 0.40]
    print(f"developable + in-domain + MODEL-AGREED (bp>=0.50): {len(gated)}/{len(df)}; "
          f"novel (Tanimoto<0.4): {len(novel)}", flush=True)
    if len(gated):
        print(f"pred_pchembl: max {gated.pred_pchembl.max():.2f}, "
              f"median {gated.pred_pchembl.median():.2f}  "
              f"(genus capped ~6.4; known-active mean 6.34)")
        print(f"binder_prob median {gated.binder_prob.median():.2f}\n")
        print("Top 12 (potent, developable, model-agreed):")
        print(gated.head(12)[["pred_pchembl", "binder_prob", "qed", "mw", "ad_tanimoto",
                              "acyl", "ring", "arm"]].to_string(index=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
