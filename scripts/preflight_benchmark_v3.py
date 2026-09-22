"""Audit the frozen potency sample and prepare inputs without running GNINA."""
import argparse
import importlib.util
import json
from pathlib import Path

import numpy as np
import pandas as pd
from rdkit import Chem, rdBase

from benchmark_v3_potency import ACTIVITIES, potency_table, isomeric
from gnina_checkpoints import cached, digest, input_identity_matches, load_plan, write_json


def run(root, output):
    plan = load_plan(root)
    assert plan['purpose'] == 'potency_ranking_benchmark_v3'
    manifest = json.loads((root / 'selection_manifest.json').read_text())
    assert digest(ACTIVITIES) == manifest['activities_sha256'] == plan['inputs'][ACTIVITIES.name]
    assert digest(root / 'potency_selection.csv') == manifest['selection_sha256']
    assert digest(Path(__file__).with_name('benchmark_v3_potency.py')) == plan['evaluation_source_sha256']
    selection = pd.read_csv(root / 'potency_selection.csv')
    assert len(selection) == 140 and selection.identity.nunique() == 140
    assert selection.smiles.map(isomeric).equals(selection.identity)
    counts = selection[selection.source == 'v3_new'].potency_bin.value_counts()
    assert len(counts) == 5 and (counts == 24).all()
    truth = potency_table(ACTIVITIES).set_index('identity')
    assert truth.index.is_unique
    assert np.allclose(selection.pchembl_median, truth.loc[selection.identity].pchembl_median)
    planned = [isomeric(row[0]) for b in plan['batches'] if b['stage'] == 'controls' for row in b['data']]
    assert len(planned) == 140 and set(planned) == set(selection.identity)
    rows, fingerprint = cached(root, plan)
    reuse = json.loads((root / 'reuse_provenance.json').read_text())
    donor = Path(reuse['batches'][0]['donor_directory']).parents[1]
    donor_plan = load_plan(donor)
    donor_rows, _ = cached(donor, donor_plan)
    assert digest(donor / 'plan.json') == plan['donor_plan_sha256']
    assert donor_plan['plan_id'] == reuse['donor_plan_id'] == plan['donor_plan_id']
    for item in reuse['batches']:
        key = item['batch']
        assert digest(Path(item['donor_directory']) / 'receipt.json') == item['donor_receipt_sha256']
        assert digest(root / 'donor_archives' / (key + '.tar.gz')) == item['import_archive_sha256']
        assert rows[key] == donor_rows[key]
    output.mkdir(parents=True, exist_ok=False)
    spec = importlib.util.spec_from_file_location('frozen_runtime', root / 'runtime.py')
    runtime = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(runtime)
    report = {'plan_id': plan['plan_id'], 'selection_sha256': manifest['selection_sha256'],
              'local_rdkit': rdBase.rdkitVersion, 'gpu_rdkit': fingerprint['rdkit_version'],
              'donor_verified_batches': len(donor_rows), 'reused_verified_batches': len(reuse['batches']),
              'molecules': len(selection), 'new_bin_counts': counts.to_dict(), 'batches': [],
              'scope': 'Local preparation only; GPU environment preparation still required.'}
    for batch in plan['batches']:
        directory = output / batch['key']
        directory.mkdir()
        record = {'batch': batch['key'], 'count': len(batch['data'])}
        try:
            references = runtime.prepare_inputs(batch['data'], directory, plan['seed'])
            molecules = list(Chem.SDMolSupplier(str(directory / 'input.sdf'), removeHs=True))
            assert len(molecules) == len(references)
            for i, mol in enumerate(molecules):
                assert input_identity_matches(mol, references[f'm{i}'], f'm{i}')
                assert np.isfinite(mol.GetConformer().GetPositions()).all()
            record['passed'] = True
            record['input_sha256'] = digest(directory / 'input.sdf')
        except Exception as exc:
            record.update(passed=False, error=f'{type(exc).__name__}: {exc}')
        report['batches'].append(record)
        report['passed'] = all(b['passed'] for b in report['batches']) and len(report['batches']) == len(plan['batches'])
        write_json(output / 'report.json', report)
        print(json.dumps(record), flush=True)
    return report


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--plan', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    result = run(args.plan.resolve(), args.output.resolve())
    raise SystemExit(0 if result['passed'] else 1)
