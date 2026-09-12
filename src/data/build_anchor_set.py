"""Build a reproducible anchor snapshot from current aggregated ligand measurements.

This versioned selection policy does not reconstruct historical manually selected
anchors. Use a separate --output when comparing against a historical benchmark.
"""
import argparse
import hashlib
import json
from pathlib import Path

import pandas as pd

PROC = Path(__file__).resolve().parents[2] / "data/processed"


def select_anchors(ligands):
    required = {"canonical_smiles", "molecule_chembl_id", "pchembl_value", "direct_binding",
                "mw", "logp", "qed", "hbd", "hba"}
    if not required.issubset(ligands.columns):
        raise ValueError(f"Missing anchor input columns: {required - set(ligands.columns)}")
    if not ligands.direct_binding.isin([True, False]).all():
        raise ValueError("Invalid direct-binding flags")
    selected = ligands[ligands.direct_binding & (ligands.pchembl_value >= 6)
                       & ligands.mw.between(250, 500) & (ligands.logp <= 5)
                       & (ligands.qed >= 0.5) & (ligands.hbd <= 5) & (ligands.hba <= 10)]
    return selected.sort_values(["pchembl_value", "canonical_smiles"], ascending=[False, True])


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, default=PROC / "fkbp12_ligands.csv")
    parser.add_argument("--output", type=Path, default=PROC / "fkbp12_druglike_anchors.csv")
    parser.add_argument("--overwrite", action="store_true")
    args = parser.parse_args(argv)
    if args.output.exists() and not args.overwrite:
        raise FileExistsError("Anchor snapshot exists; use a new output or explicit --overwrite")
    anchors = select_anchors(pd.read_csv(args.input))
    if len(anchors) < 20:
        raise ValueError("Fewer than 20 qualifying anchors; cannot build the standard benchmark")
    args.output.parent.mkdir(parents=True, exist_ok=True)
    anchors.to_csv(args.output, index=False)
    manifest = {"policy": "direct_binding_druglike_v1", "count": len(anchors),
                "input_sha256": hashlib.sha256(args.input.read_bytes()).hexdigest(),
                "output_sha256": hashlib.sha256(args.output.read_bytes()).hexdigest()}
    args.output.with_suffix(".manifest.json").write_text(json.dumps(manifest, indent=2) + "\n")
    print(f"Wrote {len(anchors)} anchors to {args.output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
