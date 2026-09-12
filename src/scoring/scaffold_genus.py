"""Markush-genus analysis of the routable lead series (local, CPU, `lumen` env).

The batch retro screen surfaced a recurring, catalog-routable, model-AGREED scaffold among
the developable candidates: an N-(arylsulfonyl)-3-(arylmethoxy)-azacycle
(pyrrolidine/piperidine). A recurring synthesizable series -- not a single point -- is
what a composition-of-matter provisional patents (PATH_TO_VALIDATION section 5). This
script enumerates every pool member of that series, cross-references the retro-screen
solvability, checks novelty vs known FKBP12 ligands, and prints the Markush core + the
R-group variation actually explored.

Out: results/phase2b/scaffold_genus.csv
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

P2B = ROOT / "results" / "phase2b"
CAND = P2B / "retro_screen_candidates.csv"     # 179 developable/in-domain, with SA
RETRO = P2B / "retro_screen_results.csv"       # solved flags

# the genus pharmacophore: a ring N bearing a sulfonyl, AND a ring carbon bearing an
# arylmethyl ether (O-CH2-aromatic). Two SMARTS combined (AND).
SULF_N_RING = Chem.MolFromSmarts("[NX3;R]S(=O)(=O)[#6]")
BENZYLOXY_RING = Chem.MolFromSmarts("[#6;R][OX2][CH2]c")
# stability liability: ether O on the carbon ALPHA to the ring N = N,O-acetal
# (hemiaminal ether), hydrolytically labile. This is the real SAR axis in this series.
NO_ACETAL = Chem.MolFromSmarts("[NX3;R][CX4;R][OX2]")


def in_series(smi: str) -> bool:
    m = Chem.MolFromSmiles(smi)
    return bool(m and m.HasSubstructMatch(SULF_N_RING) and m.HasSubstructMatch(BENZYLOXY_RING))


def is_no_acetal(smi: str) -> bool:
    m = Chem.MolFromSmiles(smi)
    return bool(m and m.HasSubstructMatch(NO_ACETAL))


def main() -> int:
    cand = pd.read_csv(CAND)
    retro = pd.read_csv(RETRO)
    if "status" not in retro:
        retro["status"] = retro.solved.map({1: "solved", 0: "not_found"}).fillna("unknown")
    retro = retro[["smiles", "solved", "steps", "status"]]
    retro.loc[~retro.status.isin(["solved", "not_found"]), "solved"] = float("nan")
    df = cand.merge(retro, on="smiles", how="left", validate="many_to_one")
    series = df[df.smiles.map(in_series)].copy()
    series["no_acetal"] = series.smiles.map(is_no_acetal)   # True = labile N,O-acetal
    series = series.sort_values(["solved", "pred_pchembl"], ascending=[False, False])
    print(f"pool developable {len(df)} -> series members {len(series)} "
          f"(routable {int((series.solved == 1).sum())})", flush=True)

    cols = ["pred_pchembl", "binder_prob", "qed", "mw", "ad_tanimoto", "sa_score",
            "solved", "steps", "status", "no_acetal", "smiles"]
    P2B.mkdir(parents=True, exist_ok=True)
    series[cols].to_csv(P2B / "scaffold_genus.csv", index=False)

    print("\n=== N-(arylsulfonyl)-3-(arylmethoxy)-azacycle series ===")
    show = series[cols].copy()
    show["solved"] = show["solved"].map({1.0: "YES", 0.0: "no"}).fillna("n/a")
    print(show.to_string(index=False))

    routable = series[series.solved == 1]
    agreed = series[(series.binder_prob >= 0.40)]
    acetal = series[series.no_acetal]
    print(f"\nseries size {len(series)} | routable {len(routable)} | "
          f"model-agreed (bp>=0.40) {len(agreed)} | "
          f"novel (Tanimoto<0.4) {int((series.ad_tanimoto < 0.40).sum())}")
    print(f"pred_pchembl range {series.pred_pchembl.min():.2f}-{series.pred_pchembl.max():.2f}; "
          f"SA range {series.sa_score.min():.2f}-{series.sa_score.max():.2f}")

    # The real SAR axis: ether position (alpha to N = labile N,O-acetal) vs stable ether
    print(f"\n=== SAR axis: N,O-acetal (labile) vs stable ether ===")
    print(f"N,O-acetal members (ether alpha to ring N): {len(acetal)} — "
          f"binder_prob {acetal.binder_prob.min():.2f}-{acetal.binder_prob.max():.2f}, "
          f"routable {int((acetal.solved == 1).sum())}/{len(acetal)}")
    stable = series[~series.no_acetal]
    print(f"stable-ether members (beta):               {len(stable)} — "
          f"binder_prob {stable.binder_prob.min():.2f}-{stable.binder_prob.max():.2f}, "
          f"routable {int((stable.solved == 1).sum())}/{len(stable)}")
    print("N,O-acetal is a structural liability flag, not measured instability.")
    print("No route found within a search budget does not establish unsynthesizability.")
    print(f"Unassessed or failed searches: {series.solved.isna().sum()}; excluded from negative labels.")

    # Markush: describe the R-group variation actually explored
    print("\n=== Markush core (variable positions) ===")
    print("Matched motifs: ring N-sulfonyl and ring-C-O-CH2-aryl.")
    print("These motif checks do not establish ring size, substitution position, or patent scope.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
