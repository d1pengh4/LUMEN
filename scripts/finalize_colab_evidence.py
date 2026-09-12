"""Validate downloaded GPU artifacts and decide the next gate for a frozen queue."""
import argparse
import hashlib
import json
import math
import sys
import tarfile
from pathlib import Path

import pandas as pd
from rdkit import Chem

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'src/scoring'))
from gnina_validation import control_gate
from gnina_runtime import parse_scores


def verified_scores(directory, expected):
    manifest = json.loads((directory / 'manifest.json').read_text())
    if (manifest['seed'] != 42 or manifest['config']['exhaustiveness'] != 8
            or manifest['config']['num_modes'] != 5
            or manifest['input_sha256'] != hashlib.sha256((directory / 'input.sdf').read_bytes()).hexdigest()
            or manifest['source_sha256'] != hashlib.sha256((directory / 'source.pdb').read_bytes()).hexdigest()):
        raise ValueError('Unexpected or corrupted scoring protocol/input')
    if manifest['data'] != [list(pair) for pair in expected]:
        raise ValueError('Run input differs from the frozen candidate/control list')
    rows = json.loads((directory / 'scores.json').read_text())
    pose_scores = parse_scores(directory / 'docked.sdf',
                               {f'm{i}': Chem.MolFromSmiles(smiles) for i, (smiles, _) in enumerate(expected)}, 5)
    if len(rows) != len(expected) or sorted(row['index'] for row in rows) != list(range(len(expected))):
        raise ValueError('Incomplete or duplicate score identities')
    for row in rows:
        smiles, label = expected[row['index']]
        if (row['smiles'] != smiles or row['label'] != label or not math.isfinite(row['cnnaffinity'])
                or abs(row['cnnaffinity'] - pose_scores[f"m{row['index']}"]) > 1e-8):
            raise ValueError('Mismatched/nonfinite score')
    return rows


def matched_protocols(control, candidate):
    first = json.loads((control / 'manifest.json').read_text())
    second = json.loads((candidate / 'manifest.json').read_text())
    for field in ('source_sha256', 'gnina_sha256', 'preparation'):
        if not first.get(field) or first[field] != second.get(field):
            raise ValueError(f'Controls and candidates differ in {field}')
    for name in ('rec.pdb', 'ref.pdb'):
        if (control / name).read_bytes() != (candidate / name).read_bytes():
            raise ValueError(f'Controls and candidates differ in {name}')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('campaign', type=Path)
    parser.add_argument('--evidence', type=Path)
    parser.add_argument('--retro-directory', type=Path)
    args = parser.parse_args()
    campaign = args.campaign.resolve()
    output = campaign / 'evidence_v2.csv'
    if output.exists():
        raise FileExistsError(output)
    download = campaign / 'gpu_download'
    destination = campaign / 'gpu_extracted'
    destination.mkdir(exist_ok=False)
    with tarfile.open(download / 'gpu_results.tar.gz') as archive:
        for member in archive.getmembers():
            if (not (member.isfile() or member.isdir())
                    or not (destination / member.name).resolve().is_relative_to(destination)):
                raise ValueError('Unsafe archive member')
        archive.extractall(destination)
    outcome = json.loads((destination / 'outcome.json').read_text())
    evidence = pd.read_csv(args.evidence or campaign / 'evidence_v1.csv')
    evidence = evidence.rename(columns={'steps': 'search_reported_steps'})
    audits = json.loads(((args.retro_directory or campaign / 'retrosynthesis') / 'route_audit.json').read_text())
    route_counts, reaction_counts, unclassified = [], [], []
    for row in evidence.itertuples():
        routes = audits.get(row.candidate_id)
        complete = [route for route in routes or [] if route['all_leaves_in_stock_snapshot']]
        if row.route_status == 'solved' and not complete:
            raise ValueError('Solved route claim has no stock-complete audited tree')
        route_counts.append(len(complete) if routes is not None else None)
        reaction_counts.append(min((route['reaction_count'] for route in complete), default=None))
        unclassified.append(min((route['unclassified_reactions'] for route in complete), default=None))
    evidence['stock_complete_route_count'] = route_counts
    evidence['proposed_complete_route_reactions'] = reaction_counts
    evidence['unclassified_reactions_in_complete_routes'] = unclassified
    evidence['current_vendor_availability'] = 'not_verified'
    decision = {'gpu_outcome': outcome, 'full_project_passes': 0,
                'decision': 'repair_execution_before_ranking', 'cnn_target_passes': 0,
                'pending': ['chemistry_review', 'replicated_md', 'selectivity', 'bmp_function', 'experimental_validation']}
    evidence['gpu_docking_status'] = 'execution_incomplete'
    if (destination / 'controls/scores.json').exists():
        controls = json.loads((ROOT / 'src/config/gnina_campaigns.json').read_text())['colab_gnina_gate']['data']
        rows = verified_scores(destination / 'controls', controls)
        gate = control_gate(rows)
        decision.update(gate)
        if not gate['control_gate_passed']:
            decision['decision'] = 'control_discrimination_failed_do_not_rank'
            evidence['gpu_docking_status'] = 'control_gate_failed'
        elif (destination / 'candidates/scores.json').exists():
            matched_protocols(destination / 'controls', destination / 'candidates')
            queue = pd.read_csv(campaign / 'gpu_queue.csv')
            refs = pd.read_csv(campaign / 'reference_rescore.csv')
            expected = list(zip(queue.smiles, queue.candidate_id)) + list(zip(refs.smiles, refs.candidate_id))
            rows = verified_scores(destination / 'candidates', expected)
            scores = pd.DataFrame(rows).rename(columns={'label': 'candidate_id'})
            scores.to_csv(campaign / 'gpu_scores_with_references.csv', index=False)
            evidence = evidence.merge(scores[['candidate_id', 'smiles', 'cnnaffinity']],
                                      on=['candidate_id', 'smiles'], validate='one_to_one')
            if len(evidence) != len(queue):
                raise ValueError('Candidate evidence join lost rows')
            evidence['gpu_docking_status'] = 'single_receptor_scored_controls_passed'
            evidence['cnn_target_pass'] = evidence.strict_pass & (evidence.cnnaffinity >= 7.)
            decision['cnn_target_passes'] = int(evidence.cnn_target_pass.sum())
            strict_scores = evidence.loc[evidence.strict_pass, 'cnnaffinity']
            decision['best_strict_cnnaffinity'] = float(strict_scores.max()) if len(strict_scores) else None
            decision['decision'] = ('review_target_hits_for_replicated_md' if decision['cnn_target_passes'] >= 3
                                    else 'evaluated_shortlist_target_not_reached_use_results_for_next_analog_hypothesis')
    evidence.to_csv(output, index=False)
    (campaign / 'next_gate_decision.json').write_text(json.dumps(decision, indent=2) + '\n')
    print(json.dumps(decision, indent=2))


if __name__ == '__main__':
    main()
