"""Supplemental diagnostics cannot evaluate partial evidence as complete."""
import sys
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
from benchmark_v3_diagnostics import analyze, correlation, nonstereo, scaffold


class DiagnosticsTests(unittest.TestCase):
    def test_insufficient_and_constant_scores_are_not_a_pass(self):
        self.assertIsNone(correlation([1, 1, 1], [1, 2, 3])['rho'])
        self.assertIsNone(correlation([1, 2], [1, 2])['rho'])
        self.assertAlmostEqual(correlation([1, 2, 3], [3, 2, 1])['rho'], -1.)

    def test_stereo_does_not_split_exclusion_identity(self):
        self.assertEqual(nonstereo('C[C@H](O)CC'), nonstereo('C[C@@H](O)CC'))
        self.assertEqual(scaffold('CC'), scaffold('CCCC'))
        self.assertEqual(scaffold('Cc1ccccc1'), scaffold('Oc1ccccc1'))

    def test_incomplete_benchmark_stops_before_reading_export(self):
        plan = {'purpose': 'potency_ranking_benchmark_v3',
                'batches': [{'key': 'potency_000', 'stage': 'controls'}]}
        with patch('benchmark_v3_diagnostics.load_plan', return_value=plan), \
             patch('benchmark_v3_diagnostics.cached', return_value=({}, None)):
            with self.assertRaisesRegex(ValueError, 'Complete verified'):
                analyze(Path('missing'), Path('missing'), Path('missing'), Path('missing'))
