"""Uncertainty annotation must preserve evidence gaps and non-probabilistic scope."""
import sys
import unittest
from pathlib import Path
from types import SimpleNamespace

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'src/scoring'))
from annotate_uncertainty import annotate
from gnina_validation import control_gate


class Tree:
    def __init__(self, value):
        self.value = value

    def predict(self, x):
        return np.full(len(x), self.value)

    def predict_proba(self, x):
        return np.tile([1 - self.value, self.value], (len(x), 1))


class EvidenceAnnotation(unittest.TestCase):
    def test_control_gate_direction_and_ties(self):
        for positive, negative, expected in [(7, 5, 1), (5, 7, 0), (6, 6, .5)]:
            rows = [{'label': 1, 'cnnaffinity': positive}] * 20 + [{'label': 0, 'cnnaffinity': negative}] * 40
            gate = control_gate(rows)
            self.assertEqual(gate['control_auc'], expected)
            self.assertEqual(gate['control_gate_passed'], expected >= .70)

    def test_control_gate_rejects_incomplete_or_nonfinite(self):
        rows = [{'label': 1, 'cnnaffinity': 7}] * 20 + [{'label': 0, 'cnnaffinity': 5}] * 40
        with self.assertRaises(ValueError):
            control_gate(rows[:-1])
        rows[0] = {'label': 1, 'cnnaffinity': float('nan')}
        with self.assertRaises(ValueError):
            control_gate(rows)

    def test_disagreement_is_separate_from_unknown_biology(self):
        scorer = SimpleNamespace(clf=SimpleNamespace(estimators_=[Tree(.2), Tree(.8)]),
                                 reg=SimpleNamespace(estimators_=[Tree(5), Tree(7)]))
        inputs = pd.DataFrame({'smiles': ['CCO'], 'strict_pass': [False], 'exploration_pass': [True]})
        result = annotate(inputs, scorer).iloc[0]
        self.assertAlmostEqual(result.classifier_tree_sd, .3)
        self.assertAlmostEqual(result.regressor_tree_sd, 1.)
        self.assertEqual(result.bmp_function_status, 'not_evaluated')
        self.assertEqual(result.calcineurin_risk_status, 'not_evaluated')
        self.assertEqual(result.uncertainty_interpretation, 'uncalibrated_tree_dispersion')
        self.assertEqual(result.acquisition_role, 'exploratory_evaluation')


if __name__ == '__main__':
    unittest.main()
