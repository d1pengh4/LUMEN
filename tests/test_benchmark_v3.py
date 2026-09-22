"""Potency workflow regressions; synthetic scores are never scientific evidence."""
import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
import benchmark_v3_potency as evaluator
from gnina_checkpoints import digest, export_evidence, next_batch


class PotencyWorkflow(unittest.TestCase):
    def test_continuous_labels_complete_without_binary_gate(self):
        batch = {'key': 'potency_000', 'stage': 'controls'}
        plan = {'purpose': 'potency_ranking_benchmark_v3', 'batches': [batch]}
        self.assertEqual(next_batch(plan, {}), (batch, 'pending'))
        with patch('gnina_checkpoints.control_gate', side_effect=AssertionError('binary gate called')):
            self.assertEqual(next_batch(plan, {'potency_000': [{'label': 5.5}]}),
                             (None, 'scores_complete'))
        plan['batches'].append({'key': 'candidate', 'stage': 'candidates'})
        with self.assertRaisesRegex(ValueError, 'cannot authorize'):
            next_batch(plan, {})

    def test_dispatch_exports_actual_potency_decision_and_rejects_missing(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            smiles = ['C', 'CC', 'CCC', 'CCCC', 'CCCCC', 'CCCCCC']
            selection = pd.DataFrame({'smiles': smiles, 'identity': smiles,
                                      'pchembl_median': [4., 5., 6., 7., 8., 9.]})
            selection.to_csv(root / 'potency_selection.csv', index=False)
            (root / 'selection_manifest.json').write_text(json.dumps({
                'selection_sha256': digest(root / 'potency_selection.csv')}))
            directory = root / 'checkpoints' / 'potency_000'
            directory.mkdir(parents=True)
            (directory / 'receipt.json').write_text('{}')
            plan = {'purpose': 'potency_ranking_benchmark_v3', 'plan_id': 'synthetic',
                    'batches': [{'key': 'potency_000', 'stage': 'controls'}],
                    'evaluation_source_sha256': digest(Path(evaluator.__file__))}
            rows = {'potency_000': [{'smiles': s, 'cnnaffinity': float(i)}
                                    for i, s in enumerate(smiles)]}
            with patch('gnina_checkpoints.load_plan', return_value=plan), \
                 patch.object(evaluator, 'load_plan', return_value=plan), \
                 patch.object(evaluator, 'cached', return_value=(rows, {})), \
                 patch.object(evaluator, 'REPLICATES', 100):
                decision = export_evidence(root, root / 'absent_campaign', root / 'export')
                self.assertTrue(decision['potency_ranking_passed'])
                self.assertEqual(decision['status'], 'scores_complete')
                self.assertEqual(decision['n'], 6)
                self.assertAlmostEqual(decision['spearman_rho'], 1.)
                with patch.object(evaluator, 'cached', return_value=({}, {})):
                    with self.assertRaisesRegex(ValueError, 'Incomplete benchmark'):
                        export_evidence(root, root, root / 'missing')
                for row in rows['potency_000']:
                    row['cnnaffinity'] *= -1
                decision = export_evidence(root, root, root / 'negative')
                self.assertFalse(decision['potency_ranking_passed'])
                self.assertEqual(decision['next_step'], 'demote_gnina_to_pose_signal')


if __name__ == '__main__':
    unittest.main()
