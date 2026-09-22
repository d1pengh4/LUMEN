"""Frozen batch plans and validated, immutable local GNINA checkpoints."""
import hashlib
import json
import shutil
import sys
import tarfile
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'src/scoring'))
from gnina_validation import control_gate
from gnina_runtime import parse_scores, same_connectivity


def digest(path):
    with Path(path).open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def identity(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True).encode()).hexdigest()


def write_json(path, value):
    tmp = path.with_suffix('.tmp')
    tmp.write_text(json.dumps(value, indent=2) + '\n')
    tmp.replace(path)


def prepare(campaign, destination, source, size=5):
    import pandas as pd
    if not 1 <= size <= 10:
        raise ValueError('Batch size must be 1..10')
    frozen = json.loads((ROOT / 'src/config/gnina_campaigns.json').read_text())
    queue = pd.read_csv(campaign / 'gpu_queue.csv')
    refs = pd.read_csv(campaign / 'reference_rescore.csv')
    candidates = list(map(list, zip(queue.smiles, queue.candidate_id)))
    candidates += list(map(list, zip(refs.smiles, refs.candidate_id)))
    if len(set(row[1] for row in candidates)) != len(candidates):
        raise ValueError('Duplicate candidate identifiers')
    controls = frozen['colab_gnina_gate']['data']
    control_gate([{'label': label, 'cnnaffinity': 0.} for _, label in controls])
    batches = []
    for stage, rows in [('smoke', frozen['colab_gnina_smoke']['data']),
                        ('controls', controls), ('candidates', candidates)]:
        for start in range(0, len(rows), size):
            batches.append({'key': f'{stage}_{start:03d}', 'stage': stage, 'start': start,
                            'data': rows[start:start + size],
                            'config': {'name': stage, 'kind': {'smoke': 'smoke', 'controls': 'gate', 'candidates': 'candidate'}[stage],
                                       'exhaustiveness': 4 if stage == 'smoke' else 8,
                                       'num_modes': 1 if stage == 'smoke' else 5}})
    plan = {'schema': 1, 'seed': 42, 'threshold': .70, 'batch_size': size,
            'source_sha256': digest(source), 'batches': batches,
            'runtime_sha256': digest(ROOT / 'src/scoring/gnina_runtime.py'),
            'inputs': {name: digest(campaign / name) for name in ['gpu_queue.csv', 'reference_rescore.csv']},
            'scope': 'New batched protocol; historical partial scores cannot be imported'}
    plan['plan_id'] = identity(plan)
    destination.mkdir(parents=True, exist_ok=False)
    shutil.copyfile(source, destination / 'source.pdb')
    shutil.copyfile(ROOT / 'src/scoring/gnina_runtime.py', destination / 'runtime.py')
    write_json(destination / 'plan.json', plan)
    return plan


def load_plan(root):
    plan = json.loads((root / 'plan.json').read_text())
    body = {k: v for k, v in plan.items() if k != 'plan_id'}
    if (identity(body) != plan['plan_id'] or digest(root / 'source.pdb') != plan['source_sha256']
            or digest(root / 'runtime.py') != plan['runtime_sha256']):
        raise ValueError('Frozen plan/source/runtime changed')
    return plan


def input_identity_matches(mol, reference, name):
    """Preserve specified stereo; unspecified centers may be realized by embedding."""
    from rdkit import Chem
    return (mol is not None and mol.HasProp('_Name') and mol.GetProp('_Name') == name
            and same_connectivity(mol, reference)
            and mol.HasSubstructMatch(reference, useChirality=True))


def verify(directory, batch, plan):
    from rdkit import Chem
    manifest = json.loads((directory / 'manifest.json').read_text())
    if (manifest['data'] != batch['data'] or manifest['config'] != batch['config']
            or manifest['seed'] != plan['seed'] or manifest['source_sha256'] != plan['source_sha256']
            or digest(directory / 'source.pdb') != plan['source_sha256']
            or digest(directory / 'input.sdf') != manifest['input_sha256']
            or manifest['preparation'] != {'mmff_max_iterations': 2000, 'require_convergence': True}):
        raise ValueError('Checkpoint input/protocol mismatch')
    command = ['-r', 'rec.pdb', '-l', 'input.sdf', '--autobox_ligand', 'ref.pdb',
               '-o', 'docked.sdf', '--cnn_scoring', 'rescore', '--exhaustiveness',
               str(batch['config']['exhaustiveness']), '--num_modes',
               str(batch['config']['num_modes']), '--seed', str(plan['seed'])]
    if manifest['command'][1:] != command:
        raise ValueError('Checkpoint command differs from frozen protocol')
    inputs = list(Chem.SDMolSupplier(str(directory / 'input.sdf'), removeHs=True))
    if len(inputs) != len(batch['data']):
        raise ValueError('Input molecule count changed')
    for i, (mol, pair) in enumerate(zip(inputs, batch['data'])):
        reference = Chem.MolFromSmiles(pair[0])
        if not input_identity_matches(mol, reference, f'm{i}'):
            raise ValueError('Input molecule identity changed')
    # Reconstruct receptor files from the frozen source, not merely from receipts.
    lines = (directory / 'source.pdb').read_text().splitlines()
    for name, prefix in [('rec.pdb', 'ATOM'), ('ref.pdb', 'HETATM')]:
        selected = [line for line in lines if line.startswith(prefix) and line[21:22] == 'A'
                    and (prefix == 'ATOM' or line[17:20].strip() == 'FK5')]
        if not selected or (directory / name).read_text() != '\n'.join(selected) + '\nEND\n':
            raise ValueError('Checkpoint receptor/reference changed')
    scores = parse_scores(directory / 'docked.sdf',
                          {f'm{i}': Chem.MolFromSmiles(row[0]) for i, row in enumerate(batch['data'])},
                          batch['config']['num_modes'])
    expected = [{'index': i, 'smiles': smiles, 'label': label, 'cnnaffinity': scores[f'm{i}']}
                for i, (smiles, label) in enumerate(batch['data'])]
    if json.loads((directory / 'scores.json').read_text()) != expected:
        raise ValueError('Stored scores disagree with poses/identities')
    fingerprint = {key: manifest[key] for key in ['gnina_sha256', 'rdkit_version', 'preparation', 'source_sha256', 'seed']}
    if not fingerprint['gnina_sha256'] or not fingerprint['rdkit_version']:
        raise ValueError('Missing runtime identity')
    return expected, fingerprint


def cached(root, plan):
    rows, fingerprint = {}, None
    for batch in plan['batches']:
        path = root / 'checkpoints' / batch['key']
        if not path.exists():
            continue
        receipt = json.loads((path / 'receipt.json').read_text())
        if receipt['plan_id'] != plan['plan_id']:
            raise ValueError('Checkpoint from a different plan')
        actual = {p.name: digest(p) for p in path.iterdir() if p.name != 'receipt.json'}
        if actual != receipt['files']:
            raise ValueError('Checkpoint file corruption')
        scores, current = verify(path, batch, plan)
        if fingerprint is not None and fingerprint != current:
            raise ValueError('Mixed binary/preparation environments')
        fingerprint = current
        rows[batch['key']] = scores
    return rows, fingerprint


def next_batch(plan, rows):
    if plan.get('purpose') == 'potency_ranking_benchmark_v3':
        if any(b['stage'] not in {'smoke', 'controls'} for b in plan['batches']):
            raise ValueError('Potency benchmark cannot authorize candidate batches')
        for batch in plan['batches']:
            if batch['key'] not in rows:
                return batch, 'pending'
        return None, 'scores_complete'
    for stage in ['smoke', 'controls', 'candidates']:
        if stage == 'candidates':
            controls = [row for b in plan['batches'] if b['stage'] == 'controls' for row in rows[b['key']]]
            if not control_gate(controls, plan['threshold'])['control_gate_passed']:
                return None, 'control_gate_failed'
        for batch in plan['batches']:
            if batch['stage'] == stage and batch['key'] not in rows:
                return batch, 'pending'
    return None, 'scores_complete'


def accept(root, archive_path, batch, plan):
    rows, existing = cached(root, plan)
    required, _ = next_batch(plan, rows)
    if required != batch:
        raise ValueError('Batch is not the next eligible checkpoint')
    parent = root / 'checkpoints'
    parent.mkdir(exist_ok=True)
    destination = parent / batch['key']
    if destination.exists():
        raise FileExistsError(destination)
    with tempfile.TemporaryDirectory(dir=parent, prefix='.incoming-') as tmp:
        work = Path(tmp)
        with tarfile.open(archive_path) as archive:
            members = archive.getmembers()
            if len({m.name for m in members}) != len(members):
                raise ValueError('Duplicate archive members')
            for member in members:
                if not member.isfile() or Path(member.name).name != member.name or member.name == 'receipt.json':
                    raise ValueError('Unsafe checkpoint archive')
            archive.extractall(work)
        _, current = verify(work, batch, plan)
        if existing is not None and current != existing:
            raise ValueError('Mixed binary/preparation environments')
        write_json(work / 'receipt.json', {'plan_id': plan['plan_id'],
                   'archive_sha256': digest(archive_path),
                   'files': {p.name: digest(p) for p in work.iterdir()}})
        work.rename(destination)


def repair_charge_bond_records(path):
    """Fix a narrow writer artifact in a completed pose file: a charge-separated
    pair [A+]-[B-] emitted with a multiple bond gives the anionic atom an
    impossible valence, so the record fails parsing entirely. Demoting that bond
    to single restores the representation the input used; coordinates, atom
    order and the property block are preserved verbatim. Returns the repaired
    record indices; any other malformation is rejected."""
    from rdkit import Chem
    records = Path(path).read_text().split('$$$$\n')
    repaired = []
    for i, record in enumerate(records):
        if not record.strip():
            continue
        head, sep, props = record.partition('M  END\n')
        if not sep:
            raise ValueError(f'Record {i} lacks an M  END terminator')
        if Chem.MolFromMolBlock(head + sep, sanitize=True, removeHs=False) is not None:
            continue
        mol = Chem.MolFromMolBlock(head + sep, sanitize=False, removeHs=False)
        if mol is None:
            raise ValueError(f'Record {i} unreadable even without sanitization')
        rw = Chem.RWMol(mol)
        fixed = False
        for bond in rw.GetBonds():
            a, z = bond.GetBeginAtom(), bond.GetEndAtom()
            if (bond.GetBondType() != Chem.BondType.SINGLE
                    and {a.GetFormalCharge(), z.GetFormalCharge()} == {1, -1}):
                bond.SetBondType(Chem.BondType.SINGLE)
                bond.SetIsAromatic(False)
                fixed = True
        if not fixed:
            raise ValueError(f'Record {i} is malformed for an unsupported reason')
        mol = rw.GetMol()
        Chem.AssignStereochemistryFrom3D(mol)
        new_block = Chem.MolToMolBlock(mol)
        if Chem.MolFromMolBlock(new_block, sanitize=True, removeHs=False) is None:
            raise ValueError(f'Repair did not produce a sanitizable record {i}')
        records[i] = new_block + props
        repaired.append(i)
    Path(path).write_text('$$$$\n'.join(records))
    return repaired


def recover_parser_archive(archive_path, output, outcome, batch, plan):
    """Derive missing score JSON from completed poses after a narrow parser failure.

Never rewrite the raw archive or treat process/preparation/docking failures as
successful. Corrected local validation must still accept every pose and protocol.
"""
    from rdkit import Chem
    error = outcome.get('error', '')
    identity_fail = 'ValueError: Molecule identity changed for ' in error
    malformed_fail = 'ValueError: Malformed or unscored GNINA pose' in error
    if (outcome.get('returncode') != 1 or 'scores = parse_scores(' not in error
            or not (identity_fail or malformed_fail)):
        raise ValueError('Not a supported post-docking parser failure')
    if output.exists():
        raise FileExistsError(output)
    with tempfile.TemporaryDirectory() as tmp:
        work = Path(tmp)
        with tarfile.open(archive_path) as archive:
            members = archive.getmembers()
            if len({m.name for m in members}) != len(members):
                raise ValueError('Duplicate archive members')
            for member in members:
                if not member.isfile() or Path(member.name).name != member.name:
                    raise ValueError('Unsafe recovery archive')
            archive.extractall(work)
        if (work / 'scores.json').exists():
            raise ValueError('Refusing to replace existing score JSON')
        repaired = repair_charge_bond_records(work / 'docked.sdf') if malformed_fail else []
        scores = parse_scores(work / 'docked.sdf',
                              {f'm{i}': Chem.MolFromSmiles(row[0]) for i, row in enumerate(batch['data'])},
                              batch['config']['num_modes'])
        rows = [{'index': i, 'smiles': smiles, 'label': label, 'cnnaffinity': scores[f'm{i}']}
                for i, (smiles, label) in enumerate(batch['data'])]
        write_json(work / 'scores.json', rows)
        verify(work, batch, plan)
        write_json(work / 'parser_recovery.json', {
            'raw_archive_sha256': digest(archive_path), 'remote_outcome': outcome,
            'repaired_pose_records': repaired,
            'repair_rule': 'demoted multiple bond on [A+]-[B-] charge-separated pairs; coords/props preserved',
            'validator_source_sha256': digest(ROOT / 'src/scoring/gnina_runtime.py'),
            'scope': 'Local parser correction only; no docking rerun or score modification'})
        partial = output.with_suffix('.part')
        with tarfile.open(partial, 'w:gz') as archive:
            for path in work.iterdir():
                archive.add(path, arcname=path.name)
        partial.replace(output)


def export_evidence(root, campaign, destination):
    """Join only complete, verified batches into a new evidence directory."""
    import pandas as pd
    plan = load_plan(root)
    if plan.get('purpose') == 'potency_ranking_benchmark_v3':
        from benchmark_v3_potency import export_benchmark
        return export_benchmark(root, destination)
    if plan.get('purpose') == 'property_matched_benchmark_v2':
        from benchmark_gpu import export_benchmark
        return export_benchmark(root, destination)
    for name, expected in plan['inputs'].items():
        if digest(campaign / name) != expected:
            raise ValueError('Campaign differs from frozen plan')
    rows, _ = cached(root, plan)
    _, status = next_batch(plan, rows)
    if status == 'pending':
        raise ValueError('Incomplete batch evidence')
    controls = [row for b in plan['batches'] if b['stage'] == 'controls' for row in rows[b['key']]]
    decision = dict(control_gate(controls, plan['threshold']), status=status,
                    plan_id=plan['plan_id'], full_project_passes=0)
    evidence_path = campaign / 'evidence_routes_v2.csv'
    provenance = json.loads(evidence_path.with_suffix('.manifest.json').read_text())
    if digest(evidence_path) != provenance['output_sha256']:
        raise ValueError('Input evidence changed')
    for path, expected in provenance['source_sha256'].items():
        if digest(path) != expected:
            raise ValueError('Input evidence source changed')
    evidence = pd.read_csv(evidence_path)
    if status == 'scores_complete':
        scores = pd.DataFrame([row for b in plan['batches'] if b['stage'] == 'candidates' for row in rows[b['key']]])
        scores = scores.rename(columns={'label': 'candidate_id'}).drop(columns='index')
        result = evidence.merge(scores, on=['candidate_id', 'smiles'], validate='one_to_one')
        if len(result) != len(evidence):
            raise ValueError('Incomplete evidence identity join')
        evidence = result
        evidence['gpu_docking_status'] = 'batched_single_receptor_controls_passed'
        evidence['cnn_target_pass'] = evidence.strict_pass & (evidence.cnnaffinity >= 7.)
        decision['cnn_target_passes'] = int(evidence.cnn_target_pass.sum())
        decision['next_step'] = ('review_for_replicated_docking_and_md' if decision['cnn_target_passes'] >= 3
                                 else 'review_shortfall_before_next_design')
    else:
        evidence['gpu_docking_status'] = 'control_gate_failed'
        decision['next_step'] = 'review_scoring_protocol_do_not_rank'
    destination.mkdir(parents=True, exist_ok=False)
    if status == 'scores_complete':
        scores.to_csv(destination / 'scores_with_references.csv', index=False)
    evidence.to_csv(destination / 'evidence.csv', index=False)
    write_json(destination / 'decision.json', decision)
    write_json(destination / 'manifest.json', {'plan_id': plan['plan_id'],
               'source_evidence_sha256': digest(evidence_path),
               'checkpoint_receipts': {key: digest(root / 'checkpoints' / key / 'receipt.json') for key in rows},
               'evidence_sha256': digest(destination / 'evidence.csv')})
    return decision
