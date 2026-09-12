"""Render saved route-proposal candidates using chemically faithful RDKit depictions."""
import argparse
from pathlib import Path

import pandas as pd
from rdkit import Chem
from rdkit.Chem import Draw


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('evidence', type=Path)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    if args.output.exists():
        raise FileExistsError(args.output)
    rows = pd.read_csv(args.evidence)
    rows = rows[rows.route_status == 'solved'].sort_values('candidate_id')
    if rows.empty:
        raise ValueError('No candidates with proposed routes')
    mols = [Chem.MolFromSmiles(s) for s in rows.smiles]
    if any(m is None for m in mols):
        raise ValueError('Invalid candidate structure')
    legends = [f'{r.candidate_id}\nPred pChEMBL {r.pred_pchembl:.2f}; SA {r.sa_score:.2f}\nRoute proposed; biology untested'
               for r in rows.itertuples()]
    svg = Draw.MolsToGridImage(mols, molsPerRow=3, subImgSize=(430, 350),
                              legends=legends, useSVG=True)
    args.output.write_text(svg)
    print(f'Rendered {len(rows)} route-proposal structures to {args.output}')


if __name__ == '__main__':
    main()
