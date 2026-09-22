"""Prepare score-independent diagnostics; analyze only complete v3 evidence.

These descriptive sensitivity analyses never override the frozen primary gate.
"""
import argparse
import json
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from rdkit import Chem
from rdkit.Chem import Descriptors, Crippen, Lipinski
from rdkit.Chem.Scaffolds import MurckoScaffold
from scipy.stats import spearmanr

from benchmark_v3_potency import ACTIVITIES, BINDING_TYPES, isomeric
from gnina_checkpoints import ROOT, cached, digest, load_plan, next_batch, write_json


def nonstereo(smiles):
    return Chem.MolToSmiles(Chem.MolFromSmiles(smiles), isomericSmiles=False)


def scaffold(smiles):
    mol = Chem.MolFromSmiles(smiles)
    core = MurckoScaffold.GetScaffoldForMol(mol)
    # Conservatively keep all acyclic molecules in one diagnostic cluster.
    return Chem.MolToSmiles(core, isomericSmiles=False) or '<acyclic>'


def prepare(root, output):
    plan = load_plan(root)
    manifest = json.loads((root / 'selection_manifest.json').read_text())
    if digest(ACTIVITIES) != plan['inputs'][ACTIVITIES.name]:
        raise ValueError('Source activities changed')
    if digest(root / 'potency_selection.csv') != manifest['selection_sha256']:
        raise ValueError('Selection changed')
    selected = pd.read_csv(root / 'potency_selection.csv')
    raw = pd.read_csv(ACTIVITIES)
    raw['identity'] = raw.canonical_smiles.map(isomeric)
    raw = raw[raw.standard_type.isin(BINDING_TYPES)]
    model_path = ROOT / 'models/fkbp12_rf_regressor.joblib'
    model = joblib.load(model_path)
    metadata = model.lumen_metadata_
    references = metadata['reference_smiles']
    training_identity = set(map(nonstereo, references))
    training_scaffold = set(map(scaffold, references))
    records = []
    for row in selected.itertuples():
        activity = raw[raw.identity == row.identity]
        direct = activity[activity.standard_type.isin(['Ki', 'Kd']) & (activity.assay_type == 'B')]
        mol = Chem.MolFromSmiles(row.smiles)
        records.append(dict(identity=row.identity, source=row.source,
            pchembl_median=row.pchembl_median,
            assay_b_only=bool(len(activity) and activity.assay_type.eq('B').all()),
            direct_b_median=float(direct.pchembl_value.median()) if len(direct) else None,
            assay_ids=';'.join(sorted(activity.assay_chembl_id.dropna().unique())),
            scaffold=scaffold(row.smiles), mw=Descriptors.MolWt(mol), logp=Crippen.MolLogP(mol),
            hbd=Lipinski.NumHDonors(mol), hba=Lipinski.NumHAcceptors(mol),
            rotatable_bonds=Lipinski.NumRotatableBonds(mol),
            rf_training_identity_overlap=nonstereo(row.smiles) in training_identity,
            rf_training_scaffold_overlap=scaffold(row.smiles) in training_scaffold))
    table = pd.DataFrame(records)
    output.mkdir(parents=True, exist_ok=False)
    table.to_csv(output / 'diagnostic_inputs.csv', index=False)
    report = {'plan_id': plan['plan_id'], 'n': len(table),
        'assay_b_only_n': int(table.assay_b_only.sum()),
        'direct_b_n': int(table.direct_b_median.notna().sum()),
        'scaffolds': table.scaffold.nunique(),
        'largest_scaffold_n': int(table.scaffold.value_counts().max()),
        'rf_training_n': len(references),
        'rf_training_identity_overlap_n': int(table.rf_training_identity_overlap.sum()),
        'rf_training_scaffold_overlap_n': int(table.rf_training_scaffold_overlap.sum()),
        'rf_model_sha256': digest(model_path),
        'rf_training_source_sha256': metadata['source_sha256'],
        'activities_sha256': digest(ACTIVITIES),
        'selection_sha256': digest(root / 'potency_selection.csv'),
        'diagnostic_inputs_sha256': digest(output / 'diagnostic_inputs.csv'),
        'scope': 'Score-independent sample audit; deployed RF in-sample predictions cannot validate ranking.'}
    write_json(output / 'input_manifest.json', report)
    return report


def correlation(x, y):
    x, y = np.asarray(x, float), np.asarray(y, float)
    valid = np.isfinite(x) & np.isfinite(y)
    x, y = x[valid], y[valid]
    if len(x) < 3 or len(np.unique(x)) < 2 or len(np.unique(y)) < 2:
        return {'n': len(x), 'rho': None, 'status': 'insufficient_or_constant'}
    return {'n': len(x), 'rho': float(spearmanr(x, y).statistic), 'status': 'descriptive'}


def analyze(root, inputs, evidence, output):
    plan = load_plan(root)
    verified, _ = cached(root, plan)
    if next_batch(plan, verified)[1] != 'scores_complete':
        raise ValueError('Complete verified benchmark required; do not analyze partial scores')
    manifest = json.loads((inputs / 'input_manifest.json').read_text())
    exported = json.loads((evidence / 'manifest.json').read_text())
    if manifest['plan_id'] != plan['plan_id'] or exported['plan_id'] != plan['plan_id']:
        raise ValueError('Plan mismatch')
    for file, expected in [(inputs / 'diagnostic_inputs.csv', manifest['diagnostic_inputs_sha256']),
                           (evidence / 'evidence.csv', exported['evidence_sha256']),
                           (root / 'potency_selection.csv', manifest['selection_sha256'])]:
        if digest(file) != expected:
            raise ValueError('Input artifact changed')
    for key in verified:
        if digest(root / 'checkpoints' / key / 'receipt.json') != exported['checkpoint_receipts'][key]:
            raise ValueError('Checkpoint export mismatch')
    scores = pd.read_csv(evidence / 'evidence.csv')[['identity', 'cnnaffinity']]
    table = pd.read_csv(inputs / 'diagnostic_inputs.csv').merge(scores, on='identity', validate='one_to_one')
    if len(table) != manifest['n']:
        raise ValueError('Incomplete join')
    subsets = {'all': table, 'assay_b_only': table[table.assay_b_only],
               'new_only': table[table.source == 'v3_new'],
               'reuse_only': table[table.source == 'v2_reuse']}
    report = {'plan_id': plan['plan_id'], 'scope': 'Supplemental only; no replacement gate',
              'subsets': {k: correlation(t.cnnaffinity, t.pchembl_median) for k, t in subsets.items()},
              'direct_b': correlation(table.cnnaffinity, table.direct_b_median),
              'descriptor_baselines': {k: correlation(table[k], table.pchembl_median)
                  for k in ['mw', 'logp', 'hbd', 'hba', 'rotatable_bonds']}}
    # Resample scaffold clusters with all their molecules; retain invalid draws.
    rng = np.random.default_rng(20260917)
    groups = [g for _, g in table.groupby('scaffold', sort=True)]
    draws = []
    for _ in range(2000):
        sample = pd.concat([groups[i] for i in rng.integers(0, len(groups), len(groups))])
        draws.append(correlation(sample.cnnaffinity, sample.pchembl_median)['rho'])
    finite = [v for v in draws if v is not None]
    report['scaffold_bootstrap'] = {'clusters': len(groups), 'replicates': len(draws),
        'invalid_draws': len(draws) - len(finite), 'seed': 20260917,
        'percentile_95': np.quantile(finite, [.025, .975]).tolist() if len(finite) == len(draws) else None}
    output.mkdir(parents=True, exist_ok=False)
    table.to_csv(output / 'joined.csv', index=False)
    write_json(output / 'diagnostics.json', report)
    write_json(output / 'manifest.json', {'plan_id': plan['plan_id'],
        'script_sha256': digest(Path(__file__)), 'input_manifest_sha256': digest(inputs / 'input_manifest.json'),
        'evidence_manifest_sha256': digest(evidence / 'manifest.json'),
        'joined_sha256': digest(output / 'joined.csv'), 'diagnostics_sha256': digest(output / 'diagnostics.json')})
    return report


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action', choices=['prepare', 'analyze'])
    parser.add_argument('--plan', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--inputs', type=Path)
    parser.add_argument('--evidence', type=Path)
    args = parser.parse_args()
    if args.action == 'analyze' and (args.inputs is None or args.evidence is None):
        parser.error('analyze requires --inputs and --evidence')
    result = prepare(args.plan, args.output) if args.action == 'prepare' else analyze(
        args.plan, args.inputs, args.evidence, args.output)
    print(json.dumps(result, indent=2))
