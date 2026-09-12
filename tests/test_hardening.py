"""Adversarial checks across file, process, and scientific-inference boundaries."""
import contextlib
import importlib.util
import io
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import numpy as np
import pandas as pd
from rdkit import Chem
from rdkit.Chem import AllChem

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'src/scoring'))
sys.path.insert(0, str(ROOT / 'src/data'))
from gnina_runtime import parse_scores, run_campaign
from pipeline_io import parse_generation_log, record_gate, read_candidate_pool
from retro_status import check_route
from local_tools import run_tool
from collect_chembl_ligands import clean_activities, aggregate_ligands


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, ROOT / path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


class GNINAIntegrity(unittest.TestCase):
    def write_pose(self, path, smiles='CCO', name='m0', score='7.0'):
        mol = Chem.AddHs(Chem.MolFromSmiles(smiles))
        AllChem.EmbedMolecule(mol, randomSeed=42)
        mol.SetProp('_Name', name)
        mol.SetProp('CNNaffinity', score)
        with Chem.SDWriter(str(path)) as writer:
            writer.write(mol)

    def test_identity_completeness_and_finite_score(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / 'out.sdf'
            expected = {'m0': Chem.MolFromSmiles('CCO')}
            self.write_pose(path)
            self.assertEqual(parse_scores(path, expected, 1), {'m0': 7.0})
            for kwargs in ({'smiles': 'c1ccccc1'}, {'name': 'm1'}, {'score': 'nan'}):
                self.write_pose(path, **kwargs)
                with self.assertRaises(ValueError):
                    parse_scores(path, expected, 1)
            self.write_pose(path)
            with self.assertRaises(ValueError):
                parse_scores(path, {**expected, 'm1': Chem.MolFromSmiles('CCC')}, 1)

    def test_failed_campaign_emits_no_success_block(self):
        config = {'name': 'test', 'kind': 'candidate', 'exhaustiveness': 4, 'num_modes': 1}
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            binary = root / 'gnina'
            binary.write_bytes(b'test binary')
            raw = (b'ATOM      1  CA  ALA A   1       0.000   0.000   0.000\n'
                   b'HETATM    2  C1  FK5 A 108       1.000   0.000   0.000\n')
            captured = io.StringIO()
            with patch('gnina_runtime.urllib.request.urlopen', return_value=io.BytesIO(raw)), \
                    patch('gnina_runtime.checked_run', side_effect=subprocess.CalledProcessError(1, [])), \
                    contextlib.redirect_stdout(captured):
                with self.assertRaises(subprocess.CalledProcessError):
                    run_campaign([('CCO', 'candidate')], config,
                                 ['--work-dir', str(root / 'run'), '--gnina', str(binary)])
            self.assertNotIn('===CAND_BEGIN===', captured.getvalue())
            with self.assertRaises(FileExistsError):
                run_campaign([('CCO', 'candidate')], config, ['--work-dir', str(root / 'run')])

    def test_generated_jobs_match_runtime(self):
        subprocess.run([sys.executable, '-B', str(ROOT / 'scripts/build_gnina_jobs.py'), '--check'],
                       check=True, capture_output=True)

    def test_md_pose_must_match_requested_ligand(self):
        module = load('md_pose_test', 'src/md/colab_md.py')
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / 'pose.sdf'
            self.write_pose(path)
            module.validate_pose(path, 'CCO')
            with self.assertRaises(ValueError):
                module.validate_pose(path, 'CCC')


class ArtifactIntegrity(unittest.TestCase):
    def test_failed_generation_blocks_leftover_shortlist(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / 'gen_pool_developable.csv'
            path.write_text('smiles\nCCO\n')
            record_gate(path, True)
            self.assertEqual(len(read_candidate_pool(path)), 1)
            record_gate(path, False)
            with self.assertRaises(ValueError):
                read_candidate_pool(path)
            self.assertTrue(path.exists())
            record_gate(path, True)
            path.write_text('smiles\nCCC\n')
            with self.assertRaises(ValueError):
                read_candidate_pool(path)

    def test_ketoamide_methyl_is_on_the_attachment_carbon(self):
        module = load('ketoamide_test', 'src/generation/design_ketoamide.py')
        smiles = module.build(module.ACYL['1Me-cyclopentyl'], 'N1CCC[C@H]1', 'C(=O)NCC')
        mol = Chem.MolFromSmiles(smiles)
        query = Chem.MolFromSmarts('[CX4;R]([CH3])([CX4;R])([CX4;R])C(=O)C(=O)N')
        self.assertTrue(mol.HasSubstructMatch(query))

    def test_generation_requires_complete_matching_count(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / 'gen.log'
            good = '===LUMEN_SMILES_BEGIN=== (1 molecules)\nCCO\n===LUMEN_SMILES_END===\n'
            path.write_text(good)
            self.assertEqual(parse_generation_log(path), ['CCO'])
            for bad in (good.replace('===LUMEN_SMILES_END===', ''), good + good,
                        good.replace('(1 molecules)', '(2 molecules)'), good.replace('CCO', 'invalid'),
                        good.replace('CCO', '*'), good.replace('CCO', 'CC.O')):
                path.write_text(bad)
                with self.assertRaises(ValueError):
                    parse_generation_log(path)

    def test_retro_errors_are_not_negative_labels(self):
        class Finder:
            def tree_search(self):
                raise RuntimeError('backend missing')
        result = check_route(Finder(), 'CCO')
        self.assertEqual(result['status'], 'error')
        self.assertIsNone(result['solved'])
        self.assertIn('backend missing', result['error'])

    def test_retro_worker_rejects_wrong_molecule_and_closes(self):
        module = load('retro_worker_test', 'src/generation/ga_optimize_retro.py')
        payload = json.dumps({'smiles': 'CCC', 'status': 'solved'})
        child = subprocess.Popen([sys.executable, '-u', '-c',
                                  "import time; print('###READY'); print(" + repr('###RES\t' + payload)
                                  + "); time.sleep(30)"], stdin=subprocess.PIPE,
                                 stdout=subprocess.PIPE, bufsize=0)
        with patch.object(module.subprocess, 'Popen', return_value=child):
            worker = module.RetroWorker()
        try:
            with self.assertRaises(RuntimeError):
                worker.solved('CCO')
            self.assertNotIn('CCO', worker.cache)
            self.assertIsNotNone(child.poll())
        finally:
            worker.close()

    def test_retro_budget_outcome_and_timeout_remain_distinct(self):
        class Finder:
            def tree_search(self):
                pass
            def build_routes(self):
                pass
            def extract_statistics(self):
                return {'is_solved': False}
        finder = Finder()
        self.assertEqual(check_route(finder, 'CCO')['status'], 'not_found')
        with patch.object(finder, 'tree_search', side_effect=TimeoutError('budget')):
            result = check_route(finder, 'CCO')
        self.assertEqual(result['status'], 'timeout')
        self.assertIsNone(result['solved'])

    def test_local_tool_preserves_stale_file_and_rejects_missing_output(self):
        with tempfile.TemporaryDirectory() as tmp:
            output = Path(tmp) / 'pose.sdf'
            output.write_text('previous result')
            # Real child exits zero without producing the requested output.
            with self.assertRaises(RuntimeError):
                run_tool([sys.executable, '-c', 'pass', '-o', str(output)])
            backups = list(Path(tmp).glob('previous_*/pose.sdf'))
            self.assertEqual(backups[0].read_text(), 'previous result')
            self.assertFalse(output.exists())

    def test_missing_receptor_rejected(self):
        module = load('handle_test', 'src/scoring/selectivity_handle_atomic.py')
        with tempfile.TemporaryDirectory() as tmp, patch.object(sys, 'argv', ['handle', tmp, 'L1']):
            with self.assertRaises(FileNotFoundError):
                module.main()

    def test_activity_aggregation_rejects_censored_nonfinite_and_duplicates(self):
        base = {'canonical_smiles': 'CCO', 'molecule_chembl_id': 'C1', 'standard_type': 'Ki',
                'pchembl_value': '6', 'activity_id': 1, 'standard_relation': '='}
        rows = [base, base, {**base, 'activity_id': 2, 'pchembl_value': '8'},
                {**base, 'activity_id': 3, 'pchembl_value': '10', 'standard_type': 'EC50'},
                {**base, 'activity_id': 4, 'pchembl_value': 'nan'},
                {**base, 'activity_id': 5, 'standard_relation': '>'}]
        result = aggregate_ligands(clean_activities(rows)).iloc[0]
        self.assertEqual(result.pchembl_value, 7)
        self.assertEqual(result.n_measurements, 2)

    def test_md_rejects_inconsistent_metrics_and_frames(self):
        module = load('md_summary_hardening', 'src/md/summarize_md_logs.py')
        from test_pipeline_integrity import BLOCK
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / 'run.log'
            for bad in (BLOCK.replace('frames=500', 'frames=1'),
                        BLOCK.replace('mean=1.2', 'mean=9.0'),
                        BLOCK.replace('run_kind=pilot\n', ''),
                        BLOCK.replace('production_steps=1250000', 'production_steps=25')):
                path.write_text(bad)
                self.assertIsNone(module.parse_log(path))

    def test_enrichment_metrics_reject_missing_class(self):
        module = load('enrichment_test', 'src/scoring/run_enrichment.py')
        self.assertEqual(module.roc_auc([1, 0], [-7, -5]), 1)
        for labels, scores in [([1], [-7]), ([1, 0], [-7, np.nan])]:
            with self.assertRaises(ValueError):
                module.roc_auc(labels, scores)


if __name__ == '__main__':
    unittest.main()
