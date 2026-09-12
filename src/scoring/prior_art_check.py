"""Prior-art / novelty check of the routable genus vs known FKBP12 ligands (local, CPU).

For a composition-of-matter provisional, the attorney needs evidence the scaffold is NOT
already a known FKBP12 ligand. This checks the genus against the 725 ChEMBL FKBP12 binders:
  (1) substructure: does any known ligand contain the N-(sulfonyl)-3-(arylmethoxy)piperidine
      core (or even the looser N-sulfonyl-azacycle + benzyloxy motif)?
  (2) nearest-neighbour: max ECFP4 Tanimoto of each genus member to the whole known set,
      and the single closest known ligand.

Out: results/phase2b/prior_art_novelty.csv  + printed summary.
"""
from __future__ import annotations

from pathlib import Path

import pandas as pd
from rdkit import Chem, DataStructs, RDLogger
from rdkit.Chem import AllChem

RDLogger.DisableLog("rdApp.*")
ROOT = Path(__file__).resolve().parents[2]
KNOWN = ROOT / "data" / "processed" / "fkbp12_ligands.csv"
GENUS = ROOT / "results" / "phase2b" / "scaffold_genus.csv"

# the genus core (routable stable sub-series) and a looser motif
CORE = Chem.MolFromSmarts("[cX3]S(=O)(=O)[NX3;R1][CX4;R1][CX4;R1][CX4;R1][CX4;R1]([OX2][CH2]c)")
MOTIF = Chem.MolFromSmarts("[NX3;R]S(=O)(=O)c")   # any N-arylsulfonyl on a ring N


def fp(smi):
    m = Chem.MolFromSmiles(smi)
    return AllChem.GetMorganFingerprintAsBitVect(m, 2, 2048) if m else None


def main() -> int:
    print("Dataset similarity screen only; not an exhaustive prior-art or patentability assessment.")
    known = pd.read_csv(KNOWN)
    known_mols = [(r.molecule_chembl_id, r.canonical_smiles, Chem.MolFromSmiles(r.canonical_smiles))
                  for r in known.itertuples() if Chem.MolFromSmiles(r.canonical_smiles)]
    known_fps = [(cid, smi, AllChem.GetMorganFingerprintAsBitVect(m, 2, 2048))
                 for cid, smi, m in known_mols]
    print(f"known FKBP12 ligands: {len(known_mols)}", flush=True)

    # (1) substructure prior art
    core_hits = [cid for cid, smi, m in known_mols if CORE is not None and m.HasSubstructMatch(CORE)]
    motif_hits = [cid for cid, smi, m in known_mols if m.HasSubstructMatch(MOTIF)]
    print(f"known ligands containing the genus CORE "
          f"(N-arylsulfonyl-3-(arylmethoxy)piperidine): {len(core_hits)}")
    print(f"known ligands with even the loose N-arylsulfonyl-on-ring motif: {len(motif_hits)}"
          + (f"  e.g. {motif_hits[:3]}" if motif_hits else ""))

    # (2) nearest known neighbour per genus member
    genus = pd.read_csv(GENUS)
    rows = []
    for r in genus.itertuples():
        f = fp(r.smiles)
        sims = [(DataStructs.TanimotoSimilarity(f, kf), cid, ksmi) for cid, ksmi, kf in known_fps]
        best_sim, best_cid, best_smi = max(sims)
        rows.append({"smiles": r.smiles, "pred_pchembl": r.pred_pchembl,
                     "binder_prob": r.binder_prob, "solved": r.solved,
                     "max_tanimoto_to_known": round(best_sim, 3),
                     "nearest_known_id": best_cid, "nearest_known_smiles": best_smi})
    nn = pd.DataFrame(rows).sort_values("max_tanimoto_to_known")
    nn.to_csv(ROOT / "results" / "phase2b" / "prior_art_novelty.csv", index=False)
    print(f"\ngenus nearest-known-neighbour Tanimoto: "
          f"min {nn.max_tanimoto_to_known.min():.3f}, max {nn.max_tanimoto_to_known.max():.3f}, "
          f"median {nn.max_tanimoto_to_known.median():.3f}")
    print("(ECFP4; <0.4 conventionally 'distinct scaffold', <0.3 low similarity within this dataset)\n")
    print(nn[["max_tanimoto_to_known", "pred_pchembl", "binder_prob", "solved",
              "nearest_known_id", "smiles"]].to_string(index=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
