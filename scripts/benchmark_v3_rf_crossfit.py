"""Fixed-recipe, scaffold-excluded RF predictions for the frozen v3 sample.

Retrospective diagnostic, not an independent prospective test or a candidate
release gate. No model selection/tuning; no deployed model is overwritten.
"""
import argparse
import sys
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from rdkit import DataStructs
from sklearn.ensemble import RandomForestRegressor
from sklearn.model_selection import GroupKFold

from benchmark_v3_diagnostics import correlation, nonstereo, scaffold
from gnina_checkpoints import ROOT, digest, load_plan, write_json
sys.path.insert(0, str(ROOT / 'src/scoring'))
from train_affinity_model import featurize, fp


def run(root, output):
    plan = load_plan(root)
    model_path = ROOT / 'models/fkbp12_rf_regressor.joblib'
    source = ROOT / 'data/processed/fkbp12_ligands.csv'
    model = joblib.load(model_path)
    metadata = model.lumen_metadata_
    if digest(source) != metadata['source_sha256']:
        raise ValueError('Training source changed since adopted model')
    raw = pd.read_csv(source)
    if not raw.direct_binding.isin([True, False]).all():
        raise ValueError('Invalid direct-binding labels')
    training = raw[raw.direct_binding].copy().reset_index(drop=True)
    if training.canonical_smiles.tolist() != metadata['reference_smiles']:
        raise ValueError('Training rows disagree with adopted model references')
    selection = pd.read_csv(root / 'potency_selection.csv')
    train_s = training.canonical_smiles.tolist()
    test_s = selection.smiles.tolist()
    train_groups = np.array(list(map(scaffold, train_s)))
    test_groups = np.array(list(map(scaffold, test_s)))
    union_groups = np.concatenate([train_groups, test_groups])
    assignments = np.full(len(union_groups), -1)
    for fold, (_, held) in enumerate(GroupKFold(5).split(np.zeros(len(union_groups)), groups=union_groups)):
        assignments[held] = fold
    x_train, keep = featurize(train_s)
    x_test, test_keep = featurize(test_s)
    if len(keep) != len(train_s) or len(test_keep) != len(test_s):
        raise ValueError('Invalid fingerprint row')
    y = training.pchembl_value.to_numpy(float)
    if not np.isfinite(y).all():
        raise ValueError('Nonfinite training labels')
    train_ids, test_ids = np.array(list(map(nonstereo, train_s))), np.array(list(map(nonstereo, test_s)))
    output.mkdir(parents=True, exist_ok=False)
    recipe = {'plan_id': plan['plan_id'], 'recipe': 'Morgan radius2/2048 nonchiral; RF400 random_state42; 5 GroupKFold on union scaffolds; acyclic grouped together',
        'source_sha256': digest(source), 'model_sha256': digest(model_path),
        'selection_sha256': digest(root / 'potency_selection.csv'),
        'script_sha256': digest(Path(__file__)), 'n_train': len(training), 'n_evaluation': len(selection),
        'scope': 'Retrospective fixed-recipe diagnostic; no candidate-release gate; no tuning or deployed-model mutation'}
    write_json(output / 'recipe.json', recipe)
    predictions = np.full(len(selection), np.nan)
    similarity = np.full(len(selection), np.nan)
    logs = []
    for fold in range(5):
        fit = np.flatnonzero(assignments[:len(training)] != fold)
        held = np.flatnonzero(assignments[len(training):] == fold)
        if set(train_groups[fit]) & set(test_groups[held]) or set(train_ids[fit]) & set(test_ids[held]):
            raise ValueError('Scaffold/identity leakage')
        reg = RandomForestRegressor(n_estimators=400, random_state=42, n_jobs=2)
        reg.fit(x_train[fit], y[fit])
        if len(held):
            predictions[held] = reg.predict(x_test[held])
            fps = [fp(train_s[i]) for i in fit]
            similarity[held] = [max(DataStructs.BulkTanimotoSimilarity(fp(test_s[i]), fps)) for i in held]
        log = {'fold': fold, 'training_n': len(fit), 'evaluation_n': len(held),
               'scaffold_overlap': 0, 'nonstereo_identity_overlap': 0}
        logs.append(log)
        print(log, flush=True)
    if not np.isfinite(predictions).all() or not np.isfinite(similarity).all():
        raise ValueError('Incomplete predictions')
    selection['rf_crossfit'] = predictions
    selection['rf_training_max_tanimoto'] = similarity
    selection['fold'] = assignments[len(training):]
    selection.to_csv(output / 'predictions.csv', index=False)
    write_json(output / 'diagnostics.json', {
        'all': correlation(predictions, selection.pchembl_median),
        'new_only': correlation(selection.loc[selection.source == 'v3_new', 'rf_crossfit'], selection.loc[selection.source == 'v3_new', 'pchembl_median']),
        'potency_similarity_ge_030_n': int((similarity >= .30).sum()),
        'scope': 'Potency similarity alone is not the deployed dual-AD in_domain gate. Rho is retrospective; primary GNINA gate unchanged.',
        'folds': logs})
    write_json(output / 'manifest.json', {'recipe_sha256': digest(output / 'recipe.json'),
        'predictions_sha256': digest(output / 'predictions.csv'),
        'diagnostics_sha256': digest(output / 'diagnostics.json')})


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--plan', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    run(args.plan, args.output)
