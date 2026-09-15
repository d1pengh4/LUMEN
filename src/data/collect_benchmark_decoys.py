"""Fetch a bounded, score-blind ChEMBL pool for benchmark property matching.

No molecule is asserted to be inactive. Raw pages and hashes make this snapshot
reproducible without pretending a future live API response is identical.
"""
import argparse
from concurrent.futures import ThreadPoolExecutor
import hashlib
import json
from pathlib import Path
import random
import time

import pandas as pd
import requests

URL = 'https://www.ebi.ac.uk/chembl/api/data/molecule.json'


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--local-pool', type=Path, required=True)
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=False)
    offsets = random.Random(20260915).sample(range(400000), 10)
    manifest = {'seed': 20260915, 'offsets': offsets, 'url': URL, 'pages': [],
                'source_sha256': hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
                'local_pool_sha256': hashlib.sha256(args.local_pool.read_bytes()).hexdigest(),
                'label_status': 'presumed_negative_only_after_known_ligand_exclusion'}
    def fetch(offset):
        params = {'molecule_properties__full_mwt__gte': 250,
                  'molecule_properties__full_mwt__lte': 550,
                  'molecule_properties__qed_weighted__gte': .4,
                  'limit': 1000, 'offset': offset,
                  'only': 'molecule_chembl_id,molecule_structures'}
        for attempt in range(3):
            try:
                response = requests.get(URL, params=params, timeout=60)
                response.raise_for_status()
                data = response.json()
                path = args.output / f'page_{offset:06d}.json'
                path.write_bytes(response.content)
                return {'offset': offset, 'params': params, 'sha256': hashlib.sha256(response.content).hexdigest(),
                        'count': len(data['molecules']), 'file': path.name}, data['molecules']
            except (requests.RequestException, ValueError):
                if attempt == 2:
                    raise
                time.sleep(2 ** attempt)
    rows = []
    # Four independent read-only API requests; deterministic concatenation order.
    with ThreadPoolExecutor(max_workers=4) as executor:
        for page, molecules in executor.map(fetch, offsets):
            manifest['pages'].append(page)
            (args.output / 'manifest.json').write_text(json.dumps(manifest, indent=2) + '\n')
            print(f"page {page['offset']}: {page['count']} molecules", flush=True)
            for molecule in molecules:
                smiles = (molecule.get('molecule_structures') or {}).get('canonical_smiles')
                if smiles:
                    rows.append({'name': molecule['molecule_chembl_id'], 'smiles': smiles})
    pool = pd.concat([pd.read_csv(args.local_pool)[['name', 'smiles']], pd.DataFrame(rows)], ignore_index=True)
    pool = pool.drop_duplicates(['name', 'smiles'])
    target = args.output / 'pool.csv'
    pool.to_csv(target, index=False)
    manifest.update(pool_rows=len(pool), pool_sha256=hashlib.sha256(target.read_bytes()).hexdigest(), complete=True)
    (args.output / 'manifest.json').write_text(json.dumps(manifest, indent=2) + '\n')
    print(f'Complete: {len(pool)} pool rows', flush=True)


if __name__ == '__main__':
    main()
