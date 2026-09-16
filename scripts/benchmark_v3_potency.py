"""Freeze/evaluate a potency-ranking GNINA benchmark (v3).

Benchmark-v2 asked the wrong question for the ranking currency: discriminating
known actives from property-matched presumed decoys (AUC 0.55375, gate FAILED).
The candidate-selection question is different: among molecules with measured
FKBP12 binding potency, does CNNaffinity rank the real potency? This plan
reuses the 20 verified actives and adds a stratified ChEMBL potency sample so
the answer is a Spearman correlation against pChEMBL medians, not an AUC.

Declared gate (set before any v3 scores exist): potency-ranking evidence
passes iff point Spearman rho >= 0.30 AND the lower 95% bootstrap CI > 0.
Assay heterogeneity (mixed Ki/Kd/IC50 across assays) attenuates correlation,
so the estimate is conservative; it is not an assay-calibrated affinity model.
"""
import argparse
import json
import shutil
import sys
import tarfile
from pathlib import Path

import numpy as np
import pandas as pd
from rdkit import Chem
from scipy.stats import spearmanr

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
from gnina_checkpoints import accept, cached, digest, identity, load_plan, next_batch, write_json

ACTIVITIES = ROOT / 'data' / 'processed' / 'fkbp12_activities.csv'
BINDING_TYPES = {'Ki', 'Kd', 'IC50'}
BINS = [0., 5.5, 6.5, 7.5, 8.5, 12.]
NEW_PER_BIN = 24
SEED = 20260916
RHO_GATE, REPLICATES = .30, 10000


def isomeric(smiles):
    mol = Chem.MolFromSmiles(smiles)
    return Chem.MolToSmiles(mol, isomericSmiles=True) if mol else None


def potency_table(path):
    raw = pd.read_csv(path)
    binding = raw[raw.standard_type.isin(BINDING_TYPES)]
    table = (binding.assign(identity=binding.canonical_smiles.map(isomeric))
             .dropna(subset=['identity'])
             .groupby(['molecule_chembl_id', 'identity'], as_index=False)
             .agg(smiles=('canonical_smiles', 'first'),
                  pchembl_median=('pchembl_value', 'median'),
                  n_records=('pchembl_value', 'size')))
    table['potency_bin'] = pd.cut(table.pchembl_median, BINS).astype(str)
    return table


def prepare(donor_root, output):
    source_sha = digest(ACTIVITIES)
    table = potency_table(ACTIVITIES)
    donor = load_plan(donor_root)
    cached(donor_root, donor)
    donor_batches = {b['key']: b for b in donor['batches']}
    reused_keys = [b['key'] for b in donor['batches']
                   if b['stage'] == 'smoke' or
                   (b['stage'] == 'controls' and all(r[1] == 1 for r in b['data']))]
    reused_rows = [r for key in reused_keys for r in donor_batches[key]['data'] if r[1] == 1]
    reused = pd.DataFrame({'smiles': [r[0] for r in reused_rows]})
    reused['identity'] = reused.smiles.map(isomeric)
    merged = reused.merge(table, on='identity', how='left', validate='one_to_one',
                          suffixes=('', '_chembl'))
    if merged.pchembl_median.isna().any():
        raise ValueError('Reused actives missing from ChEMBL potency table')
    if len(merged) != len(reused):
        raise ValueError('Reused actives do not map uniquely to potency rows')
    eligible = table[~table.identity.isin(reused.identity)]
    rng = np.random.default_rng(SEED)
    picks = []
    for name, group in eligible.groupby('potency_bin', observed=True):
        order = group.sample(frac=1, random_state=int(rng.integers(2 ** 31)))
        picks.append(order.head(NEW_PER_BIN))
    target = NEW_PER_BIN * (len(BINS) - 1)
    short = target - sum(len(p) for p in picks)
    selected = pd.concat(picks)
    if short > 0:  # Fill any bin shortfall from the remaining eligible pool.
        rest = eligible.drop(index=selected.index)
        selected = pd.concat([selected, rest.sample(n=short, random_state=int(rng.integers(2 ** 31)))])
    if len(selected) != target or selected.identity.duplicated().any():
        raise ValueError('Stratified selection failed size/uniqueness checks')
    batches = [dict(b) for b in donor['batches'] if b['key'] in reused_keys]
    data = [[row.smiles, round(float(row.pchembl_median), 4)]
            for row in selected.itertuples()]
    for start in range(0, len(data), 5):
        batches.append({'key': f'potency_{start:03d}', 'stage': 'controls', 'start': start,
                        'data': data[start:start + 5],
                        'config': {'name': 'potency', 'kind': 'gate', 'exhaustiveness': 8,
                                   'num_modes': 5}})
    plan = {'schema': 1, 'purpose': 'potency_ranking_benchmark_v3', 'seed': 42,
            'threshold': .70, 'batch_size': 5, 'source_sha256': donor['source_sha256'],
            'runtime_sha256': donor['runtime_sha256'], 'batches': batches,
            'inputs': {'fkbp12_activities.csv': source_sha},
            'donor_plan_id': donor['plan_id'], 'donor_plan_sha256': digest(donor_root / 'plan.json'),
            'evaluation_source_sha256': digest(Path(__file__)),
            'scope': 'Reused verified smoke/active batches + stratified ChEMBL binding-potency sample; heterogeneous assays; ranking question not discrimination'}
    plan['plan_id'] = identity(plan)
    output.mkdir(parents=True, exist_ok=False)
    for name in ['source.pdb', 'runtime.py']:
        shutil.copyfile(donor_root / name, output / name)
    write_json(output / 'plan.json', plan)
    selection = pd.concat([
        merged.rename(columns={'molecule_chembl_id': 'name'})
        .assign(source='v2_reuse')[['name', 'smiles', 'identity', 'pchembl_median',
                                    'n_records', 'potency_bin', 'source']],
        selected.rename(columns={'molecule_chembl_id': 'name'})
        .assign(source='v3_new')[['name', 'smiles', 'identity', 'pchembl_median',
                                  'n_records', 'potency_bin', 'source']]])
    selection.to_csv(output / 'potency_selection.csv', index=False)
    archive_dir = output / 'donor_archives'
    archive_dir.mkdir()
    provenance = []
    for batch in batches:
        if batch['key'] not in reused_keys:
            break
        source = donor_root / 'checkpoints' / batch['key']
        archive_path = archive_dir / (batch['key'] + '.tar.gz')
        with tarfile.open(archive_path, 'w:gz') as archive:
            for path in source.iterdir():
                if path.name != 'receipt.json':
                    archive.add(path, arcname=path.name)
        accept(output, archive_path, batch, plan)
        provenance.append({'batch': batch['key'], 'donor_directory': str(source.resolve()),
                           'donor_receipt_sha256': digest(source / 'receipt.json'),
                           'import_archive_sha256': digest(archive_path)})
    write_json(output / 'reuse_provenance.json',
               {'donor_plan_id': donor['plan_id'], 'batches': provenance})
    write_json(output / 'selection_manifest.json',
               {'activities_sha256': source_sha, 'seed': SEED,
                'binding_types': sorted(BINDING_TYPES), 'bins': BINS,
                'new_per_bin': NEW_PER_BIN,
                'selection_sha256': digest(output / 'potency_selection.csv')})
    return {'plan_id': plan['plan_id'], 'batches': len(batches),
            'reused_batches': len(provenance),
            'new_molecules': len(selected), 'total_molecules': len(selection)}


def export_benchmark(root, destination):
    plan = load_plan(root)
    if digest(Path(__file__)) != plan['evaluation_source_sha256']:
        raise ValueError('Evaluation source changed since freeze')
    verified, _ = cached(root, plan)
    batch, status = next_batch(plan, verified)
    if batch is not None:
        raise ValueError('Incomplete benchmark; missing scores cannot pass')
    rows = pd.DataFrame([r for b in plan['batches'] if b['stage'] == 'controls'
                         for r in verified[b['key']]])
    selection = pd.read_csv(root / 'potency_selection.csv')
    if digest(root / 'potency_selection.csv') != \
            json.loads((root / 'selection_manifest.json').read_text())['selection_sha256']:
        raise ValueError('Potency selection changed since freeze')
    table = rows.assign(identity=rows.smiles.map(isomeric)) \
        .merge(selection, on='identity', validate='one_to_one', suffixes=('', '_sel'))
    if len(table) != len(selection):
        raise ValueError('Incomplete potency evidence join')
    rho, p = spearmanr(table.cnnaffinity, table.pchembl_median)
    rng = np.random.default_rng(SEED)
    order = table[['cnnaffinity', 'pchembl_median']].to_numpy(float)
    samples = [spearmanr(order[rng.integers(0, len(order), len(order))],
                         axis=0).statistic for _ in range(REPLICATES)]
    interval = np.quantile(samples, [.025, .975]).tolist()
    passed = rho >= RHO_GATE and interval[0] > 0
    decision = {'spearman_rho': float(rho), 'p_value': float(p), 'n': len(table),
                'rho_gate': RHO_GATE, 'rho_percentile_95': interval,
                'replicates': REPLICATES, 'seed': SEED,
                'potency_ranking_passed': bool(passed), 'plan_id': plan['plan_id'],
                'status': status, 'full_project_passes': 0,
                'scope': 'CNNaffinity vs median pChEMBL (mixed Ki/Kd/IC50 assays); conservative ranking test, not calibrated affinity',
                'next_step': 'use_ranking_within_bounded_scope' if passed
                else 'demote_gnina_to_pose_signal'}
    destination.mkdir(parents=True, exist_ok=False)
    table.to_csv(destination / 'evidence.csv', index=False)
    write_json(destination / 'decision.json', decision)
    write_json(destination / 'manifest.json', {'plan_id': plan['plan_id'],
               'evidence_sha256': digest(destination / 'evidence.csv'),
               'checkpoint_receipts': {key: digest(root / 'checkpoints' / key / 'receipt.json')
                                       for key in verified}})
    return decision


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest='action', required=True)
    prepare_cmd = sub.add_parser('prepare')
    prepare_cmd.add_argument('--donor', type=Path, required=True)
    prepare_cmd.add_argument('--output', type=Path, required=True)
    export_cmd = sub.add_parser('export')
    export_cmd.add_argument('--plan', type=Path, required=True)
    export_cmd.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    if args.action == 'prepare':
        result = prepare(args.donor.resolve(), args.output.resolve())
    else:
        result = export_benchmark(args.plan.resolve(), args.output.resolve())
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    main()
