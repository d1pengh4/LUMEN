"""Offline recovery tests; synthetic poses are fixtures, never campaign evidence."""
import json
import sys
import tarfile
import tempfile
import unittest
from pathlib import Path

from rdkit import Chem
from rdkit.Chem import AllChem

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
from gnina_checkpoints import (accept, cached, digest, export_evidence, input_identity_matches,
                               next_batch, recover_parser_archive, repair_charge_bond_records, verify)
from gnina_runtime import same_connectivity
from run_checkpointed_colab import remote_state
from unittest.mock import patch


class Checkpoints(unittest.TestCase):
    def test_hydrogen_representation_preserves_isotopes_and_specified_stereo(self):
        explicit = Chem.MolFromSmiles('[H]/N=C(/N)c1ccccc1')
        explicit.SetProp('_Name', 'm0')
        implicit = Chem.MolFromSmiles('N=C(N)c1ccccc1')
        self.assertTrue(same_connectivity(explicit, implicit))
        self.assertTrue(input_identity_matches(explicit, implicit, 'm0'))
        opposite = Chem.MolFromSmiles('[H]/N=C(\\N)c1ccccc1')
        self.assertFalse(input_identity_matches(explicit, opposite, 'm0'))
        self.assertFalse(same_connectivity(explicit, Chem.MolFromSmiles('[2H]N=C(N)c1ccccc1')))

    def test_parser_recovery_preserves_raw_archive_and_rejects_other_failures(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            work, batch, plan, archive = self.fixture(root)
            (work / 'scores.json').unlink()
            with tarfile.open(archive, 'w:gz') as stream:
                for path in work.iterdir():
                    stream.add(path, arcname=path.name)
            original_hash = digest(archive)
            output = root / 'recovered.tar.gz'
            with self.assertRaisesRegex(ValueError, 'Not a supported'):
                recover_parser_archive(archive, output, {'returncode': 1, 'error': 'TimeoutError'}, batch, plan)
            outcome = {'returncode': 1, 'error': 'scores = parse_scores(path)\nValueError: Molecule identity changed for m0'}
            recover_parser_archive(archive, output, outcome, batch, plan)
            self.assertEqual(digest(archive), original_hash)
            accept(root, output, batch, plan)
            self.assertEqual(cached(root, plan)[0][batch['key']][0]['cnnaffinity'], 6.5)

    def test_malformed_charge_pair_records_are_repaired_and_verified(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            work, batch, plan, archive = self.fixture(root, smiles='C[S+]([O-])CC')
            # Writer artifact: [S+]=[O-] gives the anionic O an impossible
            # explicit valence, so the whole record parses as None.
            mol = next(iter(Chem.SDMolSupplier(str(work / 'docked.sdf'), removeHs=True)))
            rw = Chem.RWMol(mol)
            rw.GetBondBetweenAtoms(1, 2).SetBondType(Chem.BondType.DOUBLE)
            with Chem.SDWriter(str(work / 'docked.sdf')) as writer:
                writer.write(rw.GetMol())
            self.assertIsNone(next(iter(Chem.SDMolSupplier(str(work / 'docked.sdf'), removeHs=True))))
            (work / 'scores.json').unlink()
            with tarfile.open(archive, 'w:gz') as stream:
                for path in work.iterdir():
                    stream.add(path, arcname=path.name)
            original_hash = digest(archive)
            outcome = {'returncode': 1,
                       'error': 'scores = parse_scores(path)\nValueError: Malformed or unscored GNINA pose'}
            output = root / 'repaired.tar.gz'
            recover_parser_archive(archive, output, outcome, batch, plan)
            self.assertEqual(digest(archive), original_hash)
            accept(root, output, batch, plan)
            self.assertEqual(cached(root, plan)[0][batch['key']][0]['cnnaffinity'], 6.5)
            recovery = json.loads((root / 'checkpoints' / batch['key'] / 'parser_recovery.json').read_text())
            self.assertEqual(recovery['repaired_pose_records'], [0])
            self.assertIn('charge-separated', recovery['repair_rule'])

    def test_unsupported_malformed_record_is_not_repaired(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            work, batch, plan, archive = self.fixture(root, smiles='CF')
            bad = Chem.MolFromSmiles('CF')
            bad = Chem.AddHs(bad)
            AllChem.EmbedMolecule(bad, randomSeed=42)
            bad.SetProp('_Name', 'm0')
            bad.SetProp('CNNaffinity', '6.5')
            rw = Chem.RWMol(bad)
            rw.GetBondBetweenAtoms(0, 1).SetBondType(Chem.BondType.DOUBLE)
            with Chem.SDWriter(str(work / 'docked.sdf')) as writer:
                writer.write(rw.GetMol())
            self.assertIsNone(next(iter(Chem.SDMolSupplier(str(work / 'docked.sdf'), removeHs=True))))
            with self.assertRaises(ValueError):
                repair_charge_bond_records(work / 'docked.sdf')

    def test_input_stereo_realization_does_not_allow_specified_inversion(self):
        mol = Chem.MolFromSmiles('C[C@H](O)C(=O)O')
        mol.SetProp('_Name', 'm0')
        self.assertTrue(input_identity_matches(mol, Chem.MolFromSmiles('CC(O)C(=O)O'), 'm0'))
        self.assertTrue(input_identity_matches(mol, Chem.MolFromSmiles('C[C@H](O)C(=O)O'), 'm0'))
        self.assertFalse(input_identity_matches(mol, Chem.MolFromSmiles('C[C@@H](O)C(=O)O'), 'm0'))
        self.assertFalse(input_identity_matches(mol, Chem.MolFromSmiles('CCC(=O)O'), 'm0'))

    def fixture(self, root, key='smoke_000', binary='binary-a', smiles='CCO'):
        work = root / ('fixture-' + key)
        work.mkdir()
        batch = {'key': key, 'stage': 'smoke', 'start': 0, 'data': [[smiles, 'control']],
                 'config': {'name': 'smoke', 'kind': 'smoke', 'exhaustiveness': 4, 'num_modes': 1}}
        source = 'ATOM      1  N   GLY A   1\nHETATM    2  C   FK5 A   2\n'
        (work / 'source.pdb').write_text(source)
        (work / 'rec.pdb').write_text(source.splitlines()[0] + '\nEND\n')
        (work / 'ref.pdb').write_text(source.splitlines()[1] + '\nEND\n')
        mol = Chem.AddHs(Chem.MolFromSmiles(smiles))
        AllChem.EmbedMolecule(mol, randomSeed=42)
        mol.SetProp('_Name', 'm0')
        with Chem.SDWriter(str(work / 'input.sdf')) as writer:
            writer.write(mol)
        mol.SetProp('CNNaffinity', '6.5')
        with Chem.SDWriter(str(work / 'docked.sdf')) as writer:
            writer.write(mol)
        manifest = {'data': batch['data'], 'config': batch['config'], 'seed': 42,
                    'source_sha256': digest(work / 'source.pdb'), 'input_sha256': digest(work / 'input.sdf'),
                    'gnina_sha256': binary, 'rdkit_version': 'fixture',
                    'preparation': {'mmff_max_iterations': 2000, 'require_convergence': True},
                    'command': ['gnina', '-r', 'rec.pdb', '-l', 'input.sdf', '--autobox_ligand', 'ref.pdb',
                                '-o', 'docked.sdf', '--cnn_scoring', 'rescore', '--exhaustiveness', '4',
                                '--num_modes', '1', '--seed', '42']}
        (work / 'manifest.json').write_text(json.dumps(manifest))
        (work / 'scores.json').write_text(json.dumps([{'index': 0, 'smiles': smiles, 'label': 'control', 'cnnaffinity': 6.5}]))
        plan = {'plan_id': 'fixture-plan', 'seed': 42, 'source_sha256': manifest['source_sha256'],
                'threshold': .70, 'batches': [batch]}
        archive = root / (key + '.tar.gz')
        with tarfile.open(archive, 'w:gz') as stream:
            for path in work.iterdir():
                stream.add(path, arcname=path.name)
        return work, batch, plan, archive

    def test_valid_download_is_reusable_and_corruption_is_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            work, batch, plan, archive = self.fixture(root)
            accept(root, archive, batch, plan)
            rows, _ = cached(root, plan)
            self.assertEqual(rows[batch['key']][0]['cnnaffinity'], 6.5)
            self.assertIn(batch['key'], cached(root, plan)[0])
            (root / 'checkpoints' / batch['key'] / 'scores.json').write_text('[]')
            with self.assertRaisesRegex(ValueError, 'corruption'):
                cached(root, plan)

    def test_incomplete_archive_never_creates_checkpoint(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            _, batch, plan, archive = self.fixture(root)
            archive.write_bytes(b'partial download')
            with self.assertRaises(tarfile.ReadError):
                accept(root, archive, batch, plan)
            self.assertFalse((root / 'checkpoints' / batch['key']).exists())

    def test_other_binary_cannot_join_existing_results(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            _, first, plan, archive = self.fixture(root)
            accept(root, archive, first, plan)
            _, second, _, second_archive = self.fixture(root, 'smoke_001', 'other-binary')
            plan['batches'].append(second)
            with self.assertRaisesRegex(ValueError, 'Mixed binary'):
                accept(root, second_archive, second, plan)

    def test_receptor_score_and_command_changes_are_rejected(self):
        for target in ['rec.pdb', 'scores.json', 'manifest.json']:
            with self.subTest(target=target), tempfile.TemporaryDirectory() as tmp:
                work, batch, plan, _ = self.fixture(Path(tmp))
                path = work / target
                if target == 'manifest.json':
                    manifest = json.loads(path.read_text())
                    manifest['command'][-1] = '7'
                    path.write_text(json.dumps(manifest))
                else:
                    path.write_text('[]')
                with self.assertRaises(ValueError):
                    verify(work, batch, plan)

    def test_missing_controls_and_failed_gate_do_not_unlock_candidates(self):
        batches = [{'key': 's', 'stage': 'smoke'}, {'key': 'c', 'stage': 'controls'},
                   {'key': 'x', 'stage': 'candidates'}]
        plan = {'batches': batches, 'threshold': .70}
        rows = {'s': []}
        self.assertEqual(next_batch(plan, rows)[0]['key'], 'c')
        rows['c'] = [{'label': int(i < 20), 'cnnaffinity': float(i >= 20)} for i in range(60)]
        self.assertEqual(next_batch(plan, rows), (None, 'control_gate_failed'))
        rows['x'] = []  # even unexpected cached candidates cannot bypass a failed gate
        self.assertEqual(next_batch(plan, rows), (None, 'control_gate_failed'))
        for row in rows['c']:
            row['cnnaffinity'] = float(row['label'])
        rows.pop('x')
        self.assertEqual(next_batch(plan, rows)[0]['key'], 'x')

    def test_remote_replay_launches_only_once(self):
        with tempfile.TemporaryDirectory() as tmp:
            def execute(*args, input, **kwargs):
                import contextlib
                import io
                output = io.StringIO()
                with contextlib.redirect_stdout(output):
                    exec(input, {})
                return output.getvalue()
            with patch('run_checkpointed_colab.cli', side_effect=execute), patch('subprocess.Popen') as launch:
                launch.return_value.pid = 123
                remote_state('fake', tmp, 'pass\n')
                remote_state('fake', tmp, 'pass\n')
                self.assertEqual(launch.call_count, 1)
                with self.assertRaisesRegex(ValueError, 'identity'):
                    remote_state('fake', tmp, 'raise RuntimeError()\n')

    def test_export_retains_unknown_biology_and_rejects_source_drift(self):
        import pandas as pd
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            evidence = root / 'evidence_routes_v2.csv'
            pd.DataFrame([{'candidate_id': 'a', 'smiles': 'CCO', 'strict_pass': True,
                           'bmp_function_status': 'not_evaluated'}]).to_csv(evidence, index=False)
            evidence.with_suffix('.manifest.json').write_text(json.dumps({
                'source_sha256': {}, 'output_sha256': digest(evidence)}))
            plan = {'plan_id': 'test', 'inputs': {}, 'threshold': .70, 'batches': [
                {'key': 's', 'stage': 'smoke'}, {'key': 'c', 'stage': 'controls'},
                {'key': 'x', 'stage': 'candidates'}]}
            rows = {'s': [], 'c': [{'label': int(i < 20), 'cnnaffinity': float(i < 20)} for i in range(60)],
                    'x': [{'index': 0, 'smiles': 'CCO', 'label': 'a', 'cnnaffinity': 7.1}]}
            for key in rows:
                directory = root / 'checkpoints' / key
                directory.mkdir(parents=True)
                (directory / 'receipt.json').write_text('{}')
            with patch('gnina_checkpoints.load_plan', return_value=plan), patch('gnina_checkpoints.cached', return_value=(rows, {})):
                decision = export_evidence(root, root, root / 'export')
                self.assertEqual(decision['full_project_passes'], 0)
                self.assertEqual(decision['cnn_target_passes'], 1)
                result = pd.read_csv(root / 'export/evidence.csv')
                self.assertEqual(result.bmp_function_status[0], 'not_evaluated')
                evidence.write_text('changed')
                with self.assertRaisesRegex(ValueError, 'evidence changed'):
                    export_evidence(root, root, root / 'other')

    def test_unsafe_archive_cannot_escape_checkpoint_directory(self):
        import io
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            _, batch, plan, archive = self.fixture(root)
            with tarfile.open(archive, 'w:gz') as stream:
                member = tarfile.TarInfo('../escaped')
                member.size = 1
                stream.addfile(member, io.BytesIO(b'x'))
            with self.assertRaisesRegex(ValueError, 'Unsafe'):
                accept(root, archive, batch, plan)
            self.assertFalse((root / 'escaped').exists())


if __name__ == '__main__':
    unittest.main()
