"""Review a complete GPU export with route audit and explicit Pareto axes.

Descriptive fronts do not change the prospective strict/CNN gates. No new
biological label, affinity calibration or final therapeutic lead is inferred.
"""
import argparse
import json
import math
from pathlib import Path

import numpy as np
import pandas as pd
from rdkit import Chem

from audit_route_proposals import audit
from gnina_checkpoints import digest, load_plan, cached, write_json
from gnina_validation import control_gate


def pareto_mask(values):
    """All columns maximize; equal rows remain jointly nondominated."""
    values = np.asarray(values, dtype=float)
    if values.ndim != 2 or not np.isfinite(values).all():
        raise ValueError('Pareto axes must be finite')
    return np.array([not np.any(np.all(values >= row, axis=1) & np.any(values > row, axis=1))
                     for row in values], dtype=bool)


def review(campaign, export, output):
    decision = json.loads((export / 'decision.json').read_text())
    manifest = json.loads((export / 'manifest.json').read_text())
    if decision['status'] != 'scores_complete' or not decision['control_gate_passed']:
        raise ValueError('Complete control-validated candidate export required')
    plan_root = campaign / 'checkpointed_gpu_v1'
    plan = load_plan(plan_root)
    verified, _ = cached(plan_root, plan)
    actual_gate = control_gate([row for b in plan['batches'] if b['stage'] == 'controls'
                                for row in verified[b['key']]], plan['threshold'])
    if not actual_gate['control_gate_passed'] or actual_gate['control_auc'] != decision['control_auc']:
        raise ValueError('Decision differs from verified control evidence')
    if (manifest['plan_id'] != plan['plan_id'] or decision['plan_id'] != plan['plan_id']
            or digest(export / 'evidence.csv') != manifest['evidence_sha256']
            or set(manifest['checkpoint_receipts']) != set(verified)):
        raise ValueError('Evidence provenance mismatch')
    for key, expected in manifest['checkpoint_receipts'].items():
        if digest(plan_root / 'checkpoints' / key / 'receipt.json') != expected:
            raise ValueError('Checkpoint provenance changed')
    evidence = pd.read_csv(export / 'evidence.csv', keep_default_na=False)
    actual_scores = {(row['label'], row['smiles']): row['cnnaffinity']
                     for b in plan['batches'] if b['stage'] == 'candidates' for row in verified[b['key']]}
    for row in evidence.itertuples():
        score = actual_scores.get((row.candidate_id, row.smiles))
        if score is None or not math.isclose(score, row.cnnaffinity, rel_tol=0, abs_tol=1e-8):
            raise ValueError('Candidate evidence differs from verified poses')
    routes = campaign / 'retrosynthesis_resume'
    if not routes.exists():
        routes = campaign / 'retrosynthesis'
    records = pd.read_csv(routes / 'results.csv', keep_default_na=False)
    records = records[records.candidate_id.isin(evidence.candidate_id)]
    joined = evidence.merge(records[['candidate_id', 'smiles', 'status']],
                            on=['candidate_id', 'smiles'], validate='one_to_one')
    if len(joined) != len(evidence) or not (joined.status == joined.route_status).all():
        raise ValueError('Route evidence mismatch')
    route_hashes, counts, steps = {}, [], []
    for row in joined.itertuples():
        path = routes / f'{row.candidate_id}_routes.json'
        if not path.exists():
            if row.route_status in ('solved', 'not_found'):
                raise ValueError('Completed route search lacks raw trees')
            counts.append(None)
            steps.append(None)
            continue
        route_hashes[path.name] = digest(path)
        trees = json.loads(path.read_text())
        for tree in trees:
            if Chem.MolToSmiles(Chem.MolFromSmiles(tree['smiles'])) != Chem.MolToSmiles(Chem.MolFromSmiles(row.smiles)):
                raise ValueError('Route root identity differs from candidate')
        complete = [result for result in map(audit, trees) if result['all_leaves_in_stock_snapshot']]
        if (row.route_status == 'solved') != bool(complete):
            raise ValueError('Route status and stock-complete tree audit disagree')
        counts.append(len(complete))
        steps.append(min((tree['reaction_count'] for tree in complete), default=None))
    joined['stock_complete_route_count'] = counts
    joined['proposed_min_reactions'] = steps
    joined['current_vendor_availability'] = 'not_verified'
    joined['chemistry_feasibility'] = 'review_required'
    values = joined[['cnnaffinity', 'qed', 'sa_score']].astype(float).to_numpy()
    values[:, 2] *= -1
    joined['pareto_all_candidates'] = pareto_mask(values)
    joined['pareto_strict_candidates'] = False
    strict = joined.strict_pass.astype(bool).to_numpy()
    if strict.any():
        joined.loc[strict, 'pareto_strict_candidates'] = pareto_mask(values[strict])
    joined = joined.rename(columns={'steps': 'search_reported_steps'}).drop(columns='status')
    report = {'control_auc': decision['control_auc'], 'candidate_count': len(joined),
              'strict_cnn_target_passes': int(joined.cnn_target_pass.sum()),
              'route_proposals': int((joined.stock_complete_route_count.fillna(0) > 0).sum()),
              'strict_cnn_hits_with_route_proposals': int((joined.cnn_target_pass & (joined.stock_complete_route_count.fillna(0) > 0)).sum()),
              'pareto_axes': {'cnnaffinity': 'maximize_proxy', 'qed': 'maximize', 'sa_score': 'minimize'},
              'pareto_scope': f'descriptive within the {len(joined)}-candidate set; no change to gates',
              'next_step': decision['next_step'], 'full_project_passes': 0,
              'unassessed': ['BMP_function', 'calcineurin_NFAT', 'FKBP12.6_selectivity', 'full_ADMET', 'replicated_MD']}
    output.mkdir(parents=True, exist_ok=False)
    joined.to_csv(output / 'candidate_review.csv', index=False)
    write_json(output / 'review.json', report)
    write_json(output / 'provenance.json', {'plan_id': plan['plan_id'],
               'evidence_sha256': digest(export / 'evidence.csv'), 'route_result_sha256': digest(routes / 'results.csv'),
               'raw_route_sha256': route_hashes, 'review_sha256': digest(output / 'candidate_review.csv')})
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('campaign', type=Path)
    parser.add_argument('--export', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--watch', action='store_true', help='Wait for completed export; no GPU actions')
    args = parser.parse_args()
    if args.watch:
        import time
        while not (args.export / 'manifest.json').exists():
            state_path = args.campaign / 'checkpointed_gpu_v1/supervision/state.json'
            try:
                state = json.loads(state_path.read_text())
            except (FileNotFoundError, json.JSONDecodeError):
                state = {}
            if state.get('status') == 'repair_required':
                raise RuntimeError('GPU supervisor requires repair; review remains pending')
            time.sleep(30)
    print(json.dumps(review(args.campaign.resolve(), args.export.resolve(), args.output.resolve()), indent=2))


if __name__ == '__main__':
    main()
