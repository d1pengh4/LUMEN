"""Join candidate evidence by identity; unmeasured stages remain explicit."""
import argparse
import hashlib
import json
from pathlib import Path

import pandas as pd


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('campaign', type=Path)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--retro-directory', type=Path)
    args = parser.parse_args()
    if args.output.exists():
        raise FileExistsError(args.output)
    queue = pd.read_csv(args.campaign / 'gpu_queue.csv')
    uncertainty = pd.read_csv(args.campaign / 'uncertainty.csv', keep_default_na=False)
    fields = ['candidate_id', 'smiles', 'classifier_tree_sd', 'regressor_tree_sd', 'brenk_alerts',
              'bmp_function_status', 'calcineurin_risk_status', 'fkbp12_6_selectivity_status']
    passthrough = {'strict_pass': 'bool', 'exploration_pass': 'bool', 'in_domain': 'bool',
                   'pains_alert': 'bool', 'lipinski_pass': 'bool', 'veber_pass': 'bool',
                   'qed': 'float', 'sa_score': 'float', 'mw': 'float', 'logp': 'float',
                   'binder_prob': 'float', 'pred_pchembl': 'float', 'ad_tanimoto': 'float',
                   'strict_rejections': 'str'}
    missing = {field: kind for field, kind in passthrough.items() if field not in queue.columns}
    fields += list(missing)
    joined = queue.merge(uncertainty[fields], on=['candidate_id', 'smiles'], validate='one_to_one')
    for field, kind in missing.items():
        if kind == 'bool':
            joined[field] = joined[field].map(lambda value: value is True or str(value) == 'True')
        elif kind == 'float':
            joined[field] = joined[field].astype(float)
    if len(joined) != len(queue):
        raise ValueError('Missing uncertainty identity')
    retro = (args.retro_directory or args.campaign / 'retrosynthesis') / 'results.csv'
    if retro.exists():
        routes = pd.read_csv(retro)[['candidate_id', 'smiles', 'status', 'steps']]
        selected = routes[routes.candidate_id.isin(queue.candidate_id)]
        if len(selected.merge(queue[['candidate_id', 'smiles']], on=['candidate_id', 'smiles'], validate='one_to_one')) != len(selected):
            raise ValueError('Route identity mismatch')
        joined = joined.merge(routes, on=['candidate_id', 'smiles'], how='left', validate='one_to_one')
        joined['route_status'] = joined.pop('status').fillna('not_evaluated')
    else:
        joined['route_status'] = 'not_evaluated'
    joined['route_chemistry_review'] = 'pending'
    joined['gpu_docking_status'] = 'not_evaluated'
    joined['replicated_md_status'] = 'not_evaluated'
    joined['experimental_status'] = 'not_evaluated'
    args.output.parent.mkdir(parents=True, exist_ok=True)
    joined.to_csv(args.output, index=False)
    sources = [args.campaign / 'gpu_queue.csv', args.campaign / 'uncertainty.csv']
    if retro.exists():
        sources.append(retro)
    provenance = {str(path.resolve()): hashlib.sha256(path.read_bytes()).hexdigest()
                  for path in sources}
    args.output.with_suffix('.manifest.json').write_text(json.dumps({
        'source_sha256': provenance,
        'output_sha256': hashlib.sha256(args.output.read_bytes()).hexdigest(),
        'scope': 'Route-search and model evidence; no GPU or biological validation'}, indent=2) + '\n')
    print(json.dumps({'candidates': len(joined), 'route_status': joined.route_status.value_counts().to_dict(),
                      'full_project_passes': 0}, indent=2))


if __name__ == '__main__':
    main()
