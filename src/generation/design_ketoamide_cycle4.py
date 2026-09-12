"""Cycle-4 targeted redesign: attack the affinity<->synthesizability trade-off in the
alpha-ketoamide chemotype (local, CPU).

Motivation (from the 2026-09-12 matched-control-validated GPU result): within the
makeable ketoamide family, the single CNNaffinity>=7.0 hit (D90b7bb152662, 7.10) has a
`not_found` route (difluoro-PYRIDYL cap), while the route-solved members cap at ~6.79
(D04 chlorofluoro-BENZYL) and the cyano-PYRIDYL caps (De3/D07) are routable at 6.5-6.7.
So the lever is the amide-arm (hetero)aryl-methylamine CAP: keep the D90b/D04 acyl+ring
context, and enumerate halo/cyano (hetero)aryl caps drawn from COMMON building blocks
(picolylamines, halobenzylamines, cyanopyridylmethylamines) to find caps that are both
high-affinity and likely routable. Retrosynthesis is screened EARLY (before any GPU),
so we do not repeat "best binder is unmakeable".

This only produces LOCAL model triage + a novelty/developability gate. It is NOT a
full-project pass. Real ranking still needs the matched-control GNINA gate; routability
still needs the AiZynth screen (run separately on this output).

Out: results/design/2026-09-12-cycle4/ketoamide_cycle4.csv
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

# Acyl cap R on R-C(=O)C(=O)N< . D90b and D04 both use 1-methylcyclopentyl; keep the
# makeable low-SA set that dominated the validated ketoamide family.
ACYL = {"tBu": "CC(C)(C)", "cyclopentyl": "C1CCCC1", "1Me-cyclopentyl": "C1CCCC1(C)",
        "cyclohexyl": "C1CCCCC1"}
# Ring: proline (5) or pipecolate (6); D90b is pipecolate.
RINGS = {"proline": "N1CCC[C@H]1", "pipecolate": "N1CCCC[C@H]1"}
# C2 amide arm CAP = -C(=O)NH-CH2-(hetero)aryl. Bias to common, plausibly-routable
# building blocks that bracket the high-affinity difluoropyridyl motif.
ARM = {
    # halo/cyano benzyl (D04 = 3Cl4F is route-solved; these amines are catalog-common)
    "bz-34diF":   "C(=O)NCc1ccc(F)c(F)c1",
    "bz-3Cl4F":   "C(=O)NCc1ccc(F)c(Cl)c1",   # == D04 cap (routable anchor)
    "bz-4F":      "C(=O)NCc1ccc(F)cc1",
    "bz-4Cl":     "C(=O)NCc1ccc(Cl)cc1",
    "bz-34diCl":  "C(=O)NCc1ccc(Cl)c(Cl)c1",
    "bz-4CN":     "C(=O)NCc1ccc(C#N)cc1",
    "bz-3CN":     "C(=O)NCc1cccc(C#N)c1",
    "bz-4CF3":    "C(=O)NCc1ccc(C(F)(F)F)cc1",
    # (amino-methyl)pyridines: picolylamines + halo/cyano — the high-affinity heteroaryl
    "py3":        "C(=O)NCc1cccnc1",
    "py2":        "C(=O)NCc1ccccn1",
    "py4":        "C(=O)NCc1ccncc1",
    "py-6CN-3":   "C(=O)NCc1ccc(C#N)cn1",     # De3-like (route-solved family)
    "py-5CN-2":   "C(=O)NCc1ccc(C#N)nc1",     # D07-like (route-solved family)
    "py-5F-3":    "C(=O)NCc1cc(F)cnc1",
    "py-6F-3":    "C(=O)NCc1ccc(F)nc1",
    "py-2F-3":    "C(=O)NCc1cccnc1F",
    "py-6Cl-3":   "C(=O)NCc1ccc(Cl)nc1",
}
# Same gate thresholds as the validated ketoamide cycle; require BOTH models to agree.
AD_MIN, AD_MAX, QED_MIN, MW_MIN, MW_MAX, BINDER_MIN = 0.30, 0.65, 0.55, 250, 520, 0.50
OUT = ROOT / "results" / "design" / "2026-09-12-cycle4"

# Route-solved / not_found context from cycle-3 (for the report only).
KNOWN = {"bz-3Cl4F": "D04 6.79 route-solved", "py-6CN-3": "De3 6.73 route-solved",
         "py-5CN-2": "D07 6.57 route-solved"}


def build(acyl_frag: str, ring: str, arm: str) -> str | None:
    m = Chem.MolFromSmiles(f"{acyl_frag}C(=O)C(=O){ring}{arm}")
    return Chem.MolToSmiles(m) if m else None


def main() -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    rows = []
    for aname, afrag in ACYL.items():
        for rname, ring in RINGS.items():
            for arname, arm in ARM.items():
                smi = build(afrag, ring, arm)
                if smi:
                    rows.append({"smiles": smi, "acyl": aname, "ring": rname, "arm": arname})
    lib = pd.DataFrame(rows).drop_duplicates("smiles")
    print(f"enumerated {len(lib)} alpha-ketoamide cycle-4 members "
          f"({len(ACYL)} acyl x {len(RINGS)} ring x {len(ARM)} cap)", flush=True)

    scorer = FKBP12Scorer()
    sc = scorer.score(lib.smiles.tolist())
    df = lib.merge(sc, on="smiles", how="left")
    df = df[df.valid]
    gated = df[df.in_domain & (df.ad_tanimoto >= AD_MIN) & (df.ad_tanimoto <= AD_MAX) &
               (df.qed >= QED_MIN) & (df.mw >= MW_MIN) & (df.mw <= MW_MAX) &
               (df.binder_prob >= BINDER_MIN)].copy()
    gated = gated.sort_values("pred_pchembl", ascending=False)
    gated.to_csv(OUT / "ketoamide_cycle4.csv", index=False)
    df.to_csv(OUT / "ketoamide_cycle4_all_scored.csv", index=False)

    novel = gated[gated.ad_tanimoto < 0.40]
    print(f"developable + in-domain + MODEL-AGREED (bp>=0.50): {len(gated)}/{len(df)}; "
          f"novel (Tanimoto<0.4): {len(novel)}", flush=True)
    if len(gated):
        print(f"pred_pchembl: max {gated.pred_pchembl.max():.2f}, "
              f"median {gated.pred_pchembl.median():.2f}  (genus ~6.4; known-active mean 6.34)")
        print("\nTop 15 (fast-ML triage only; NOT GNINA, NOT a pass):")
        top = gated.head(15)[["pred_pchembl", "binder_prob", "qed", "mw", "ad_tanimoto",
                              "acyl", "ring", "arm"]]
        print(top.to_string(index=False))
        print("\nRoute-context anchors present in gated set:")
        for arm, note in KNOWN.items():
            n = int((gated.arm == arm).sum())
            print(f"  {arm:10} ({note}): {n} gated members")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
