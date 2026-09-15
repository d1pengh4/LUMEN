"""Freeze/reuse verified batches and evaluate a property-matched GNINA benchmark.

This diagnostic never advances candidates or substitutes presumed decoys for true
inactive measurements. It reuses protocol-identical active scores with provenance.
"""
import argparse
import json
import shutil
import sys
import tarfile
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'src/scoring'))
from benchmark_bias import PROPERTIES, annotate, diagnostics
from gnina_checkpoints import accept, cached, digest, identity, load_plan, next_batch, write_json
from gnina_validation import control_gate


def freeze(matched_dir, donor_root, output):
    manifest = json.loads((matched_dir / 'manifest.json').read_text())
    for path, expected in manifest['source_sha256'].items():
        if digest(path) != expected:
            raise ValueError('Matching source drift')
    for name, expected in manifest['output_sha256'].items():
        if digest(matched_dir / name) != expected:
            raise ValueError('Matching output drift')
    report = json.loads((matched_dir / 'report.json').read_text())
    if not report['composition_gate_passed']:
        raise ValueError('Composition gate did not pass')
    table = pd.read_csv(matched_dir / 'matched_controls.csv')
    fresh = annotate(table[['name', 'smiles', 'label', 'matched_active_id']])
    if len(fresh) != 60 or fresh.identity.duplicated().any() or (fresh.label == 1).sum() != 20:
        raise ValueError('Benchmark requires 60 distinct identities and 20 actives')
    if not all(p['balanced'] for p in diagnostics(fresh).values()):
        raise ValueError('Recomputed composition fails')
    active = fresh[fresh.label == 1]
    decoys = fresh[fresh.label == 0]
    if decoys.matched_active_id.value_counts().to_dict() != dict.fromkeys(active.name, 2):
        raise ValueError('Matching clusters incomplete')
    donor = load_plan(donor_root)
    cached(donor_root, donor)
    data = list(map(list, zip(fresh.smiles, fresh.label.astype(int))))
    batches = [dict(b) for b in donor['batches'] if b['stage'] == 'smoke']
    for start in range(0, len(data), 5):
        batches.append({'key': f'controls_{start:03d}', 'stage': 'controls', 'start': start,
                        'data': data[start:start + 5], 'config': {'name': 'controls', 'kind': 'gate',
                        'exhaustiveness': 8, 'num_modes': 5}})
    plan = {'schema': 1, 'purpose': 'property_matched_benchmark_v2', 'seed': 42,
            'threshold': .70, 'batch_size': 5, 'source_sha256': donor['source_sha256'],
            'runtime_sha256': donor['runtime_sha256'], 'batches': batches,
            'inputs': {'matched_controls.csv': digest(matched_dir / 'matched_controls.csv')},
            'donor_plan_id': donor['plan_id'], 'donor_plan_sha256': digest(donor_root / 'plan.json'),
            'evaluation_source_sha256': digest(Path(__file__)),
            'selection_manifest_sha256': digest(matched_dir / 'manifest.json'),
            'scope': 'Reused verified smoke/active batches; new property-matched presumed decoys; no independent active replication'}
    plan['plan_id'] = identity(plan)
    output.mkdir(parents=True, exist_ok=False)
    for name in ['source.pdb', 'runtime.py']:
        shutil.copyfile(donor_root / name, output / name)
    shutil.copyfile(matched_dir / 'matched_controls.csv', output / 'matched_controls.csv')
    shutil.copyfile(matched_dir / 'manifest.json', output / 'selection_manifest.json')
    write_json(output / 'plan.json', plan)
    donor_batches = {b['key']: b for b in donor['batches']}
    reused = []
    archive_dir = output / 'donor_archives'
    archive_dir.mkdir()
    for batch in batches:
        if donor_batches.get(batch['key']) != batch:
            break  # Only next-eligible, fully identical batches can be accepted.
        source = donor_root / 'checkpoints' / batch['key']
        archive_path = archive_dir / (batch['key'] + '.tar.gz')
        with tarfile.open(archive_path, 'w:gz') as archive:
            for path in source.iterdir():
                if path.name != 'receipt.json':
                    archive.add(path, arcname=path.name)
        accept(output, archive_path, batch, plan)
        reused.append({'batch': batch['key'], 'donor_directory': str(source.resolve()),
                       'donor_receipt_sha256': digest(source / 'receipt.json'),
                       'import_archive_sha256': digest(archive_path)})
    write_json(output / 'reuse_provenance.json', {'donor_plan_id': donor['plan_id'], 'batches': reused})
    return {'plan_id': plan['plan_id'], 'batches': len(batches), 'reused_batches': len(reused),
            'new_molecules': sum(len(b['data']) for b in batches if b['key'] not in {r['batch'] for r in reused})}


def paired_analysis(table, replicates=10000, seed=20260915):
    """Cluster bootstrap by active and its two matched decoys; max baseline per draw."""
    active = table[table.label == 1].copy()
    if active.name.duplicated().any() or not len(active):
        raise ValueError('Invalid active cluster identities')
    groups = []
    for row in active.itertuples():
        decoys = table[(table.label == 0) & (table.matched_active_id == row.name)]
        if len(decoys) != 2:
            raise ValueError('Each active requires exactly two decoys')
        groups.append([row.Index, *decoys.index])
    if len(table) != 3 * len(groups) or len(set(np.array(groups).ravel())) != len(table):
        raise ValueError('Unassigned or duplicated cluster rows')
    columns = ['cnnaffinity', *PROPERTIES]
    data = table[columns].to_numpy(float)
    if not np.isfinite(data).all():
        raise ValueError('Nonfinite benchmark scores or descriptors')
    # Use positional arrays only after mapping arbitrary DataFrame indexes.
    groups = np.array([[table.index.get_loc(i) for i in g] for g in groups])
    scores = data[groups]
    def auc(values):
        a = values[:, :, 0, :]
        d = values[:, :, 1:, :].reshape(len(values), -1, len(columns))
        difference = a[:, :, None, :] - d[:, None, :, :]
        return ((difference > 0) + .5 * (difference == 0)).mean(axis=(1, 2))
    point = auc(scores[None])[0]
    rng = np.random.default_rng(seed)
    # Chunking avoids allocating all B*n_active*n_decoy*n_descriptor floats.
    samples = []
    for start in range(0, replicates, 100):
        draws = rng.integers(0, len(groups), size=(min(100, replicates - start), len(groups)))
        samples.append(auc(scores[draws]))
    samples = np.concatenate(samples)
    strongest = np.maximum(samples[:, 1:], 1 - samples[:, 1:]).max(axis=1)
    differences = samples[:, 0] - strongest
    baseline = float(np.maximum(point[1:], 1 - point[1:]).max())
    interval = np.quantile(differences, [.025, .975]).tolist()
    return {'gnina_auc': float(point[0]), 'best_oriented_descriptor_auc': baseline,
            'auc_difference': float(point[0] - baseline), 'paired_difference_percentile_95': interval,
            'gnina_auc_percentile_95': np.quantile(samples[:, 0], [.025, .975]).tolist(),
            'replicates': replicates, 'seed': seed,
            'incremental_descriptor_evidence_passed': interval[0] > 0,
            'scope': 'Active+two-decoy cluster bootstrap; reused actives, presumed negatives, no population calibration'}


def export_benchmark(root, destination):
    plan = load_plan(root)
    if digest(Path(__file__)) != plan['evaluation_source_sha256']:
        raise ValueError('Evaluation source changed since freeze')
    if digest(root / 'matched_controls.csv') != plan['inputs']['matched_controls.csv']:
        raise ValueError('Matched dataset changed')
    verified, _ = cached(root, plan)
    batch, status = next_batch(plan, verified)
    if batch is not None:
        raise ValueError('Incomplete benchmark; missing scores cannot pass')
    rows = [r for b in plan['batches'] if b['stage'] == 'controls' for r in verified[b['key']]]
    gate = control_gate(rows, plan['threshold'])
    table = pd.read_csv(root / 'matched_controls.csv').drop(columns=['index', 'cnnaffinity'], errors='ignore')
    table = table.merge(pd.DataFrame(rows)[['smiles', 'label', 'cnnaffinity']],
                        on=['smiles', 'label'], validate='one_to_one')
    if len(table) != 60:
        raise ValueError('Incomplete matched evidence join')
    analysis = paired_analysis(table)
    passed = gate['control_gate_passed'] and analysis['incremental_descriptor_evidence_passed']
    decision = dict(gate, **analysis, plan_id=plan['plan_id'], status=status,
                    additional_benchmark_passed=passed, full_project_passes=0,
                    next_step='review_within_series_validation' if passed else 'review_scoring_limitations_before_design')
    destination.mkdir(parents=True, exist_ok=False)
    table.to_csv(destination / 'evidence.csv', index=False)
    write_json(destination / 'decision.json', decision)
    write_json(destination / 'manifest.json', {'plan_id': plan['plan_id'],
               'evidence_sha256': digest(destination / 'evidence.csv'),
               'reuse_provenance_sha256': digest(root / 'reuse_provenance.json'),
               'checkpoint_receipts': {key: digest(root / 'checkpoints' / key / 'receipt.json') for key in verified}})
    return decision


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest='action', required=True)
    prepare = sub.add_parser('prepare')
    prepare.add_argument('--matched', type=Path, required=True)
    prepare.add_argument('--donor', type=Path, required=True)
    prepare.add_argument('--output', type=Path, required=True)
    export = sub.add_parser('export')
    export.add_argument('--plan', type=Path, required=True)
    export.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    if args.action == 'prepare':
        result = freeze(args.matched.resolve(), args.donor.resolve(), args.output.resolve())
    else:
        result = export_benchmark(args.plan.resolve(), args.output.resolve())
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    main()
