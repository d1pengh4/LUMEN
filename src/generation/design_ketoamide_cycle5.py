"""Cycle-5 cap library v2: systematic di-substituted pyridylmethyl caps (local, CPU).

Motivation (from the cycle-4 matched-control-validated GNINA result): every
routable cycle-4 cap measured 6.30-6.86, while the unroutable parent D90b
(7.104) carries a DI-SUBSTITUTED difluoropyridylmethyl cap that was never
inside the cycle-4 enumeration. Cycle-4 tested only mono-substituted
pyridyls; the second substituent appears to carry the ~0.3-0.4 log affinity
gap. Hypothesis: a di-substituted pyridylmethyl cap on the D90b context can
reach CNNaffinity >=7.0 while remaining stock-routable.

Enumeration: for each picolyl regioisomer (2-, 3-, 4-(aminomethyl)pyridine =
cap attachment ortho/meta/para to ring N), place an unordered pair of
substituents drawn from {F, Cl, CN} on the remaining ring positions.
The D90b cap itself ((diF-pyridyl)methyl on the 1Me-cyclopentyl/pipecolate
context) falls inside this space for calibration.

This only produces LOCAL model triage; it is NOT a pass. Real ranking still
needs the matched-control GNINA gate and the AiZynth routability screen.

Out: results/design/2026-09-15-cycle5/ketoamide_cycle5.csv
"""
from __future__ import annotations
import itertools
import sys
from pathlib import Path

import pandas as pd
from rdkit import Chem, RDLogger

RDLogger.DisableLog("rdApp.*")
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src" / "scoring"))
from score_molecules import FKBP12Scorer  # noqa: E402

# D90b context only: the acyl+ring context in which 7.104 was measured.
ACYL = {"1Me-cyclopentyl": "C1CCCC1(C)"}
RINGS = {"pipecolate": "N1CCCC[C@H]1"}

# Pyridylmethyl cores: entry atom carries the CH2NHC(=O)- arm; ring N position
# defines the picolyl regioisomer. atoms indexed 0..5 with N first.
# 2-picolyl: CH2 ortho to N ; 3-picolyl: meta ; 4-picolyl: para
CORES = {
    "py2": "n1ccccc1C",   # (pyridin-2-yl)methyl
    "py3": "n1cccc(C)c1",  # (pyridin-3-yl)methyl
    "py4": "n1ccc(C)cc1",  # (pyridin-4-yl)methyl
}
SUBS = {"F": "F", "Cl": "Cl", "CN": "C#N"}

# Same gate thresholds as cycle-4.
AD_MIN, AD_MAX, QED_MIN, MW_MIN, MW_MAX, BINDER_MIN = 0.30, 0.65, 0.55, 250, 520, 0.50
OUT = ROOT / "results" / "design" / "2026-09-15-cycle5"


def core_with_subs(core: str, subs: dict[int, str]) -> str | None:
    """Attach substituent fragments to aromatic carbons of a pyridylmethyl core."""
    mol = Chem.RWMol(Chem.MolFromSmiles(core))
    if mol is None:
        return None
    for idx, frag in subs.items():
        atom = mol.GetAtomWithIdx(idx)
        if atom.GetAtomicNum() != 6 or not atom.GetIsAromatic() or atom.GetTotalNumHs() != 1:
            return None
        frag_mol = Chem.MolFromSmiles(frag)
        combined = Chem.RWMol(Chem.CombineMols(mol, frag_mol))
        combined.AddBond(idx, mol.GetNumAtoms(), Chem.BondType.SINGLE)
        mol = combined
        mol.GetAtomWithIdx(idx).SetNumExplicitHs(0)
        mol.GetAtomWithIdx(idx).SetNoImplicit(True)
    try:
        Chem.SanitizeMol(mol)
        return Chem.MolToSmiles(mol)
    except (ValueError, RuntimeError):
        return None


def cap_arms() -> dict[str, str]:
    """Enumerate di-substituted picolyl arms C(=O)NCH2-(di-sub pyridyl)."""
    arms = {}
    for cname, core in CORES.items():
        mol = Chem.MolFromSmiles(core)
        free = [a.GetIdx() for a in mol.GetAtoms()
                if a.GetAtomicNum() == 6 and a.GetIsAromatic() and a.GetTotalNumHs() == 1]
        for (i, j), (s1, s2) in itertools.product(
                itertools.combinations(free, 2),
                itertools.combinations_with_replacement(SUBS.items(), 2)):
            arm = core_with_subs(core, {i: s1[1], j: s2[1]})
            if arm is None:
                continue
            name = f"{cname}-{s1[0]}{i}{s2[0]}{j}"
            arms[f"C(=O)N{arm}"] = name  # keep SMILES->name unique below
    return {v: k for k, v in arms.items()}


def main() -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    arms = cap_arms()
    rows = []
    for aname, afrag in ACYL.items():
        for rname, ring in RINGS.items():
            for arname, arm in arms.items():
                m = Chem.MolFromSmiles(f"{afrag}C(=O)C(=O){ring}{arm}")
                if m:
                    rows.append({"smiles": Chem.MolToSmiles(m), "acyl": aname,
                                 "ring": rname, "arm": arname})
    lib = pd.DataFrame(rows).drop_duplicates("smiles")
    print(f"enumerated {len(lib)} cycle-5 members "
          f"({len(ACYL)} acyl x {len(RINGS)} ring x {len(arms)} caps)", flush=True)

    scorer = FKBP12Scorer()
    df = lib.merge(scorer.score(lib.smiles.tolist()), on="smiles", how="left")
    df = df[df.valid]
    gated = df[df.in_domain & df.ad_tanimoto.between(AD_MIN, AD_MAX) &
               (df.qed >= QED_MIN) & df.mw.between(MW_MIN, MW_MAX) &
               (df.binder_prob >= BINDER_MIN)].copy()
    gated = gated.sort_values("pred_pchembl", ascending=False)
    df.to_csv(OUT / "ketoamide_cycle5_all_scored.csv", index=False)
    gated.to_csv(OUT / "ketoamide_cycle5.csv", index=False)
    print(f"developable + in-domain + model-agreed: {len(gated)}/{len(df)}", flush=True)
    if len(gated):
        print(gated.head(15)[["pred_pchembl", "binder_prob", "qed", "mw",
                              "ad_tanimoto", "arm"]].to_string(index=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
