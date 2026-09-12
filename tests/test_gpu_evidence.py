"""Downloaded GPU evidence must match the molecular poses and control protocol."""
import hashlib
import json
import sys
import tempfile
import unittest
from pathlib import Path

from rdkit import Chem
from rdkit.Chem import AllChem

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
from finalize_colab_evidence import matched_protocols, verified_scores


class DownloadedEvidence(unittest.TestCase):
    def fixture(self, path):
        path.mkdir()
        (path / 'input.sdf').write_text('input snapshot')
        (path / 'source.pdb').write_text('source snapshot')
        (path / 'rec.pdb').write_text('receptor snapshot')
        (path / 'ref.pdb').write_text('reference snapshot')
        manifest = {'seed': 42, 'config': {'exhaustiveness': 8, 'num_modes': 5},
                    'input_sha256': hashlib.sha256((path / 'input.sdf').read_bytes()).hexdigest(),
                    'source_sha256': hashlib.sha256((path / 'source.pdb').read_bytes()).hexdigest(),
                    'gnina_sha256': 'same_binary', 'preparation': {'mmff_max_iterations': 2000},
                    'data': [['CCO', 'test']]}
        (path / 'manifest.json').write_text(json.dumps(manifest))
        mol = Chem.AddHs(Chem.MolFromSmiles('CCO'))
        AllChem.EmbedMolecule(mol, randomSeed=42)
        mol.SetProp('_Name', 'm0')
        mol.SetProp('CNNaffinity', '6.5')
        with Chem.SDWriter(str(path / 'docked.sdf')) as writer:
            writer.write(mol)
        rows = [{'index': 0, 'smiles': 'CCO', 'label': 'test', 'cnnaffinity': 6.5}]
        (path / 'scores.json').write_text(json.dumps(rows))
        return rows

    def test_json_cannot_disagree_with_saved_pose(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / 'run'
            rows = self.fixture(path)
            self.assertEqual(verified_scores(path, [('CCO', 'test')]), rows)
            rows[0]['cnnaffinity'] = 7.9
            (path / 'scores.json').write_text(json.dumps(rows))
            with self.assertRaises(ValueError):
                verified_scores(path, [('CCO', 'test')])

    def test_changed_input_or_expected_identity_is_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / 'run'
            self.fixture(path)
            with self.assertRaises(ValueError):
                verified_scores(path, [('CCC', 'test')])
            (path / 'input.sdf').write_text('changed input')
            with self.assertRaises(ValueError):
                verified_scores(path, [('CCO', 'test')])

    def test_controls_and_candidates_must_share_receptor(self):
        with tempfile.TemporaryDirectory() as tmp:
            control, candidate = Path(tmp) / 'control', Path(tmp) / 'candidate'
            self.fixture(control)
            self.fixture(candidate)
            matched_protocols(control, candidate)
            (candidate / 'rec.pdb').write_text('other receptor')
            with self.assertRaises(ValueError):
                matched_protocols(control, candidate)


if __name__ == '__main__':
    unittest.main()
