"""Prep for the batch retrosynthesis screen (lumen env, fast, no AiZynth).

Instead of a slow generational GA that serially blocks on 60 s retro searches, directly
answer the question that matters for the startup/patent case: does our ALREADY-EXPLORED
chemical space contain a potent molecule that is actually catalog-routable? Pool all
previously generated candidates, score + developability/domain-gate them, compute SA, and
emit them ranked by SA (routability prior) so the expensive AiZynth screen can check the
most-likely-routable ones first.

Out: results/phase2b/retro_screen_candidates.csv  (smiles, pred_pchembl, binder_prob, qed, mw, sa_score)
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
from pipeline_io import read_candidate_pool
from synth_feasibility import analyze  # noqa: E402

P2B = ROOT / "results" / "phase2b"
POOL_FILES = ["gaopt_full.csv", "ga_optimized.csv", "ga_optimized_r2.csv",
              "ga_synth_optimized.csv", "gen600_developable.csv",
              "gen_pool_developable.csv", "gen_pool_scored.csv",
              "FINAL_candidates.csv", "FINAL_optimized_combined.csv",
              "diffsbdd_scored.csv"]
AD_MIN, AD_MAX, QED_MIN, MW_MIN, MW_MAX = 0.30, 0.65, 0.50, 250, 500


def main() -> int:
    smis: set[str] = set()
    for f in POOL_FILES:
        p = P2B / f
        if not p.exists():
            continue
        d = read_candidate_pool(p)
        col = "smiles" if "smiles" in d.columns else "canonical_smiles"
        for s in d[col].dropna():
            m = Chem.MolFromSmiles(str(s))
            if m:
                smis.add(Chem.MolToSmiles(m))
    print(f"pooled {len(smis)} unique valid molecules", flush=True)

    scorer = FKBP12Scorer()
    df = scorer.score(sorted(smis))
    df = df[df.valid]
    gated = df[df.in_domain & (df.ad_tanimoto >= AD_MIN) & (df.ad_tanimoto <= AD_MAX) &
               (df.qed >= QED_MIN) & (df.mw >= MW_MIN) & (df.mw <= MW_MAX)].copy()
    gated["sa_score"] = gated.smiles.map(lambda s: analyze(s).get("sa_score", 99))
    gated = gated.sort_values("sa_score")   # routability prior: easiest first
    out = P2B / "retro_screen_candidates.csv"
    cols = ["smiles", "pred_pchembl", "binder_prob", "qed", "mw", "ad_tanimoto", "sa_score"]
    gated[cols].to_csv(out, index=False)
    print(f"developable+in-domain: {len(gated)}  -> {out}", flush=True)
    print(f"SA distribution: min {gated.sa_score.min():.2f}, "
          f"<=3.5: {(gated.sa_score<=3.5).sum()}, <=4.0: {(gated.sa_score<=4.0).sum()}, "
          f"<=4.5: {(gated.sa_score<=4.5).sum()}", flush=True)
    print("\nTop 10 lowest-SA (most-likely-routable) candidates:")
    print(gated.sort_values("sa_score")[["sa_score", "pred_pchembl", "binder_prob", "qed", "mw", "smiles"]]
          .head(10).to_string(index=False))
    print("\nTop 10 highest pred_pchembl (potency) with their SA:")
    print(gated.sort_values("pred_pchembl", ascending=False)[["pred_pchembl", "sa_score", "binder_prob", "qed", "smiles"]]
          .head(10).to_string(index=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
