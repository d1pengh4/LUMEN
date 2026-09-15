"""Matching must remain score-blind, exclusive, and fail on unmet calipers."""
import sys
import unittest
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'src/scoring'))
from benchmark_bias import PROPERTIES, diagnostics, match_decoys


class BenchmarkMatching(unittest.TestCase):
    def frame(self, names, masses):
        return pd.DataFrame({'name': names, 'identity': names, 'mw': masses,
                             'logp': 2., 'hbd': 1, 'hba': 3,
                             'rotatable_bonds': 3, 'formal_charge': 0})

    def test_global_assignment_unique_and_score_blind(self):
        a = self.frame(['a', 'b'], [300., 340.])
        d = self.frame(['w', 'x', 'y', 'z'], [295., 310., 339., 350.])
        first, _ = match_decoys(a, d)
        d['cnnaffinity'] = [100., -100., 30., -30.]
        second, _ = match_decoys(a, d)
        self.assertEqual(first.name.tolist(), second.name.tolist())
        self.assertEqual(first.name.nunique(), 4)
        self.assertEqual(first.matched_active_id.value_counts().to_dict(), {'a': 2, 'b': 2})

    def test_coverage_does_not_relax_calipers_or_reuse_decoys(self):
        a = self.frame(['a', 'b'], [300., 301.])
        d = self.frame(['w', 'x', 'y', 'z'], [300., 301., 500., 501.])
        selected, coverage = match_decoys(a, d)
        self.assertIsNone(selected)
        self.assertEqual(coverage.eligible_decoys.tolist(), [2, 2])
        d = self.frame(['w', 'x', 'y', 'z'], [300., 301., 302., 303.])
        d['formal_charge'] = 1
        self.assertIsNone(match_decoys(a, d)[0])

    def test_overlap_rejected_and_balance_cannot_hide_mass_bias(self):
        a = self.frame(['a', 'b'], [300., 301.])
        with self.assertRaisesRegex(ValueError, 'overlap'):
            match_decoys(a, a)
        d = self.frame(['w', 'x', 'y', 'z'], [400., 401., 402., 403.])
        result = diagnostics(pd.concat([a.assign(label=1), d.assign(label=0)]))
        self.assertFalse(result['mw']['balanced'])
        self.assertEqual(result['hbd']['absolute_smd'], 0.)
        self.assertEqual(result['hbd']['auc_higher_first'], .5)
        bad = pd.concat([a.assign(label=1), d.assign(label=0)])
        bad.loc[0, 'mw'] = np.nan
        with self.assertRaises(ValueError):
            diagnostics(bad)

class PairedBenchmarkAnalysis(unittest.TestCase):
    def table(self):
        rows = []
        for i in range(4):
            for j in range(3):
                rows.append({'name': f'a{i}' if j == 0 else f'd{i}_{j}',
                             'matched_active_id': f'a{i}', 'label': int(j == 0),
                             'cnnaffinity': float(j == 0), **dict.fromkeys(PROPERTIES, 1.)})
        return pd.DataFrame(rows)

    def test_cluster_bootstrap_perfect_and_tied_scores(self):
        sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
        from benchmark_gpu import paired_analysis
        table = self.table()
        table.index += 20
        result = paired_analysis(table, replicates=100)
        self.assertEqual(result['gnina_auc'], 1.)
        self.assertEqual(result['paired_difference_percentile_95'], [.5, .5])
        table['cnnaffinity'] = 1.
        result = paired_analysis(table, replicates=100)
        self.assertEqual(result['gnina_auc'], .5)
        self.assertFalse(result['incremental_descriptor_evidence_passed'])

    def test_missing_decoy_and_nonfinite_score_fail(self):
        sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
        from benchmark_gpu import paired_analysis
        table = self.table()
        with self.assertRaisesRegex(ValueError, 'two decoys'):
            paired_analysis(table.iloc[:-1], replicates=100)
        table.loc[0, 'cnnaffinity'] = np.inf
        with self.assertRaisesRegex(ValueError, 'Nonfinite'):
            paired_analysis(table, replicates=100)


class BenchmarkExport(unittest.TestCase):
    def test_control_only_export_and_incomplete_rejection(self):
        import tempfile
        from unittest.mock import patch
        sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
        import benchmark_gpu
        import gnina_checkpoints
        # Synthetic tabular fixtures; cached() is mocked, never scientific evidence.
        records, scores = [], []
        for i in range(20):
            for j in range(3):
                smiles = f'fixture_{i}_{j}'
                records.append({'name': f'a{i}' if j == 0 else f'd{i}_{j}',
                                'smiles': smiles, 'matched_active_id': f'a{i}',
                                'label': int(j == 0), **dict.fromkeys(PROPERTIES, 1.)})
                scores.append({'smiles': smiles, 'label': int(j == 0),
                               'cnnaffinity': float(j == 0)})
        plan = {'purpose': 'property_matched_benchmark_v2', 'plan_id': 'fixture',
                'evaluation_source_sha256': 'hash', 'inputs': {'matched_controls.csv': 'hash'},
                'threshold': .70, 'batches': [{'key': 'controls', 'stage': 'controls'}]}
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            pd.DataFrame(records).to_csv(root / 'matched_controls.csv', index=False)
            with patch.object(benchmark_gpu, 'load_plan', return_value=plan), \
                 patch.object(gnina_checkpoints, 'load_plan', return_value=plan), \
                 patch.object(benchmark_gpu, 'digest', return_value='hash'), \
                 patch.object(benchmark_gpu, 'cached', return_value=({'controls': scores}, None)):
                result = gnina_checkpoints.export_evidence(root, root, root / 'export')
                self.assertTrue(result['additional_benchmark_passed'])
                self.assertEqual(result['full_project_passes'], 0)
                self.assertTrue((root / 'export/manifest.json').exists())
                with patch.object(benchmark_gpu, 'next_batch', return_value=({'key': 'missing'}, 'pending')):
                    with self.assertRaisesRegex(ValueError, 'Incomplete'):
                        benchmark_gpu.export_benchmark(root, root / 'incomplete')
                self.assertFalse((root / 'incomplete').exists())


if __name__ == '__main__':
    unittest.main()
