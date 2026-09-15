"""Score-blind matching and descriptor diagnostics for frozen GNINA controls.

Random ChEMBL decoys are presumed negatives. Neither matching nor enrichment
calibrates experimental binding probability. Historical benchmarks stay intact.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from rdkit import Chem
from rdkit.Chem import Descriptors, Lipinski
from scipy.optimize import linear_sum_assignment
from scipy.stats import spearmanr
from sklearn.metrics import roc_auc_score

ROOT = Path(__file__).resolve().parents[2]
PROPERTIES = ['mw', 'logp', 'hbd', 'hba', 'rotatable_bonds']
SCALES = np.array([40., 1., 1., 2., 2.])
CALIPERS = np.array([0., 1., 1., 2., 2.])


def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def describe(smiles):
    mol = Chem.MolFromSmiles(smiles)
    if (mol is None or mol.GetNumAtoms() == 0 or len(Chem.GetMolFrags(mol)) != 1
            or any(a.GetAtomicNum() == 0 for a in mol.GetAtoms())):
        raise ValueError('Invalid or disconnected benchmark molecule')
    return dict(identity=Chem.MolToSmiles(mol, isomericSmiles=False),
                isomeric_identity=Chem.MolToSmiles(mol),
                mw=Descriptors.MolWt(mol), logp=Descriptors.MolLogP(mol),
                hbd=Lipinski.NumHDonors(mol), hba=Lipinski.NumHAcceptors(mol),
                rotatable_bonds=Lipinski.NumRotatableBonds(mol),
                formal_charge=Chem.GetFormalCharge(mol))


def annotate(frame):
    return pd.concat([frame.reset_index(drop=True),
                      pd.DataFrame([describe(s) for s in frame.smiles])], axis=1)


def diagnostics(frame):
    if set(frame.label) != {0, 1}:
        raise ValueError('Both binary classes required')
    rows = {}
    for prop in PROPERTIES:
        a = frame.loc[frame.label == 1, prop].to_numpy(float)
        d = frame.loc[frame.label == 0, prop].to_numpy(float)
        if min(len(a), len(d)) < 2 or not np.isfinite(np.r_[a, d]).all():
            raise ValueError('Insufficient or nonfinite descriptor observations')
        pooled = np.sqrt((a.var(ddof=1) + d.var(ddof=1)) / 2)
        diff = abs(a.mean() - d.mean())
        smd = float(diff / pooled) if pooled else (0. if diff == 0 else None)
        auc = float(roc_auc_score(frame.label, frame[prop]))
        rows[prop] = dict(active_median=float(np.median(a)), decoy_median=float(np.median(d)),
                          absolute_smd=smd, auc_higher_first=auc,
                          balanced=smd is not None and smd <= .25 and .35 <= auc <= .65)
    return rows


def match_decoys(active, decoys):
    """Two unique decoys per active, without scores or relaxed calipers."""
    if active.identity.duplicated().any() or decoys.identity.duplicated().any():
        raise ValueError('Duplicate normalized identities')
    if set(active.identity) & set(decoys.identity):
        raise ValueError('Active/decoy identity overlap')
    delta = np.abs(active[PROPERTIES].to_numpy(float)[:, None, :]
                   - decoys[PROPERTIES].to_numpy(float)[None, :, :])
    limits = np.broadcast_to(CALIPERS, (len(active), len(PROPERTIES))).copy()
    limits[:, 0] = .1 * active.mw.to_numpy()
    eligible = (delta <= limits[:, None, :]).all(axis=2)
    eligible &= active.formal_charge.to_numpy()[:, None] == decoys.formal_charge.to_numpy()[None, :]
    coverage = pd.DataFrame({'active_id': active.name, 'eligible_decoys': eligible.sum(axis=1)})
    costs = ((delta / SCALES) ** 2).sum(axis=2)
    costs[~eligible] = 1e12
    slots = np.repeat(costs, 2, axis=0)
    if len(decoys) < len(slots):
        return None, coverage
    ri, ci = linear_sum_assignment(slots)
    if len(ri) != len(slots) or (slots[ri, ci] >= 1e12).any():
        return None, coverage
    selected = decoys.iloc[ci].copy().reset_index(drop=True)
    selected['matched_active_id'] = active.iloc[ri // 2].name.to_numpy()
    selected['match_cost'] = slots[ri, ci]
    selected['label'] = 0
    return selected, coverage


def existing_controls(plan_root):
    sys.path.insert(0, str(ROOT / 'scripts'))
    from gnina_checkpoints import cached, load_plan
    plan = load_plan(plan_root)
    rows, _ = cached(plan_root, plan)
    controls = [dict(row) for b in plan['batches'] if b['stage'] == 'controls' for row in rows[b['key']]]
    frame = annotate(pd.DataFrame(controls))
    if len(frame) != 60 or frame.identity.duplicated().any() or (frame.label == 1).sum() != 20:
        raise ValueError('Expected 60 distinct controls, including 20 actives')
    return frame, plan


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--plan', type=Path, required=True)
    parser.add_argument('--negative-pool', type=Path, default=ROOT / 'data/processed/chembl_negatives.csv')
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=False)
    controls, plan = existing_controls(args.plan)
    known_path = ROOT / 'data/processed/fkbp12_ligands.csv'
    known = pd.read_csv(known_path).rename(columns={'canonical_smiles': 'smiles', 'molecule_chembl_id': 'name'})
    # Exclusion must cover known salts as well as their individual components.
    # Do not apply single-component benchmark eligibility to the exclusion list.
    known_mols = [Chem.MolFromSmiles(s) for s in known.smiles]
    if any(m is None for m in known_mols):
        raise ValueError('Invalid known-ligand exclusion structure')
    known['identity'] = [Chem.MolToSmiles(m, isomericSmiles=False) for m in known_mols]
    known['isomeric_identity'] = [Chem.MolToSmiles(m) for m in known_mols]
    ids = set(known.identity)
    ids.update(Chem.MolToSmiles(fragment, isomericSmiles=False)
               for m in known_mols for fragment in Chem.GetMolFrags(m, asMols=True))
    active = controls[controls.label == 1].drop(columns=['index', 'cnnaffinity']).copy()
    by_identity = known.set_index('isomeric_identity')
    active['name'] = [by_identity.loc[i, 'name'] if i in by_identity.index else f'active_{j:02d}'
                      for j, i in enumerate(active.isomeric_identity)]
    pool = pd.read_csv(args.negative_pool)[['name', 'smiles']]
    old = controls[controls.label == 0][['smiles']].copy()
    old['name'] = ['historical_decoy_' + digest_text(s)[:12] for s in old.smiles]
    pool = pd.concat([pool, old[['name', 'smiles']]], ignore_index=True)
    valid, rejected = [], []
    for row in pool.itertuples():
        try:
            valid.append(dict(name=row.name, smiles=row.smiles, **describe(row.smiles)))
        except ValueError:
            rejected.append(row.name)
    pool = pd.DataFrame(valid).sort_values(['identity', 'name']).drop_duplicates('identity')
    pool = pool[~pool.identity.isin(ids | set(active.identity))].reset_index(drop=True)
    selected, coverage = match_decoys(active, pool)
    coverage.to_csv(args.output / 'coverage.csv', index=False)
    controls.to_csv(args.output / 'historical_controls.csv', index=False)
    report = dict(source_plan_id=plan['plan_id'], historical_auc=float(roc_auc_score(controls.label, controls.cnnaffinity)),
                  historical_descriptors=diagnostics(controls), eligible_pool_size=len(pool),
                  invalid_pool_rows=rejected, matching_complete=selected is not None,
                  composition_gate_passed=False, gpu_authorized_by_composition=False)
    # Descriptive within-active potency ranking, never evidence from presumed decoys.
    potency = controls[controls.label == 1].merge(known[['isomeric_identity', 'name', 'pchembl_value', 'standard_type', 'direct_binding']],
                                                on='isomeric_identity', validate='one_to_one')
    potency.to_csv(args.output / 'historical_active_potency.csv', index=False)
    report['active_potency'] = dict(n=len(potency), direct_binding_n=int(potency.direct_binding.sum()),
        spearman=float(spearmanr(potency.cnnaffinity, potency.pchembl_value).statistic),
        minimum=float(potency.pchembl_value.min()), maximum=float(potency.pchembl_value.max()),
        scope='Selected historical active set; heterogeneous assay context, no independent validation')
    if selected is not None:
        active['matched_active_id'] = active.name
        matched = pd.concat([active, selected], ignore_index=True)
        matched['label_status'] = matched.label.map({1: 'known_active', 0: 'presumed_negative'})
        matched.to_csv(args.output / 'matched_controls.csv', index=False)
        props = diagnostics(matched)
        passed = all(p['balanced'] for p in props.values())
        report.update(matched_descriptors=props, composition_gate_passed=passed, gpu_authorized_by_composition=passed)
    else:
        active.to_csv(args.output / 'active_controls.csv', index=False)
    (args.output / 'report.json').write_text(json.dumps(report, indent=2, allow_nan=False) + '\n')
    sources = [Path(__file__), args.negative_pool, known_path, args.plan / 'plan.json',
               ROOT / 'docs/research-log/2026-09-15-benchmark-v2-plan.md']
    manifest = dict(source_sha256={str(p.resolve()): digest(p) for p in sources},
                    output_sha256={p.name: digest(p) for p in args.output.iterdir() if p.is_file()},
                    scope='Score-blind composition gate; historical scores used only for separate diagnostics')
    (args.output / 'manifest.json').write_text(json.dumps(manifest, indent=2) + '\n')
    print(json.dumps(report, indent=2))


def digest_text(value):
    return hashlib.sha256(value.encode()).hexdigest()


if __name__ == '__main__':
    main()
