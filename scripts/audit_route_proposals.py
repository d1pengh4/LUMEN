"""Audit saved route trees; stock completeness is not chemistry approval."""
import argparse
import json
from pathlib import Path

import pandas as pd
from rdkit import Chem


def audit(tree):
    leaves, reactions = [], []
    def visit(node, depth=0):
        if node.get('type') == 'reaction':
            reactions.append(node.get('metadata', {}))
            depth += 1
        children = node.get('children', [])
        if node.get('type') == 'mol' and not children:
            leaves.append(node)
        return max([depth] + [visit(child, depth) for child in children])
    depth = visit(tree)
    mol = Chem.MolFromSmiles(tree['smiles'])
    if mol is None or not leaves:
        raise ValueError('Malformed route tree')
    stereocenters = Chem.FindMolChiralCenters(mol, includeUnassigned=True, useLegacyImplementation=False)
    return {'all_leaves_in_stock_snapshot': all(leaf.get('in_stock') is True for leaf in leaves),
            'reaction_count': len(reactions), 'longest_linear_steps': depth,
            'starting_material_count': len(leaves),
            'starting_materials': [leaf['smiles'] for leaf in leaves],
            'unclassified_reactions': sum(not r.get('classification') or 'Unrecognized' in r['classification'] for r in reactions),
            'target_stereocenters': len(stereocenters),
            'target_unassigned_stereocenters': sum(label == '?' for _, label in stereocenters),
            'current_vendor_availability': 'not_verified', 'reaction_feasibility': 'chemist_review_required'}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('directory', type=Path)
    args = parser.parse_args()
    output = args.directory / 'route_audit.json'
    if output.exists():
        raise FileExistsError(output)
    report = {}
    for path in sorted(args.directory.glob('*_routes.json')):
        report[path.stem.removesuffix('_routes')] = [audit(tree) for tree in json.loads(path.read_text())]
    output.write_text(json.dumps(report, indent=2) + '\n')
    for candidate, routes in report.items():
        complete = [r for r in routes if r['all_leaves_in_stock_snapshot']]
        print(candidate, 'complete_routes=', len(complete),
              'min_reactions=', min((r['reaction_count'] for r in complete), default=None))


if __name__ == '__main__':
    main()
