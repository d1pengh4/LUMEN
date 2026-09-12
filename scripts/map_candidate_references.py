"""Map candidates to measured local ligand neighbors without transferring activity."""
import argparse
import hashlib
import json
import sys
from pathlib import Path

import pandas as pd
from rdkit import Chem, DataStructs

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'src/scoring'))
from score_molecules import FKBP12Scorer, _bitvect


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('campaign', type=Path)
    args = parser.parse_args()
    output = args.campaign / 'measured_neighbors.csv'
    if output.exists():
        raise FileExistsError(output)
    source = ROOT / 'data/processed/fkbp12_ligands.csv'
    scorer = FKBP12Scorer()
    digest = hashlib.sha256(source.read_bytes()).hexdigest()
    if digest != scorer.reg.lumen_metadata_['source_sha256']:
        raise ValueError('Current ligand table differs from model provenance')
    known = pd.read_csv(source)
    known = known[known.direct_binding.astype(bool)].reset_index(drop=True)
    fps = [_bitvect(Chem.MolFromSmiles(s)) for s in known.canonical_smiles]
    queue = pd.read_csv(args.campaign / 'gpu_queue.csv')
    records = []
    for candidate in queue.itertuples():
        similarity = DataStructs.BulkTanimotoSimilarity(_bitvect(Chem.MolFromSmiles(candidate.smiles)), fps)
        indices = sorted(range(len(known)), key=lambda i: (-similarity[i], str(known.iloc[i].molecule_chembl_id)))[:3]
        for rank, i in enumerate(indices, 1):
            ligand = known.iloc[i]
            records.append({'candidate_id': candidate.candidate_id, 'candidate_smiles': candidate.smiles,
                            'neighbor_rank': rank, 'chembl_id': ligand.molecule_chembl_id,
                            'reference_smiles': ligand.canonical_smiles, 'tanimoto': similarity[i],
                            'reference_pchembl': ligand.pchembl_value,
                            'reference_measurement_count': ligand.get('n_measurements'),
                            'activity_transfer_status': 'not_inferred'})
    pd.DataFrame(records).to_csv(output, index=False)
    output.with_suffix('.manifest.json').write_text(json.dumps({'source_sha256': digest,
        'scope': 'Nearest direct-binding references, not evidence of candidate activity'}, indent=2) + '\n')
    print(f'Wrote {len(records)} neighbor records for {len(queue)} candidates')


if __name__ == '__main__':
    main()
