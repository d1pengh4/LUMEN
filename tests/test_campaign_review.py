"""Check directions, equal candidates and invalid axes in descriptive fronts."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
from review_completed_campaign import pareto_mask


class ParetoReview(unittest.TestCase):
    def test_tradeoffs_dominance_and_ties(self):
        self.assertEqual(pareto_mask([[7, .7, -3], [6, .6, -4], [6.5, .8, -2.5], [7, .7, -3]]).tolist(),
                         [True, False, True, True])

    def test_unmeasured_axis_cannot_be_ranked(self):
        with self.assertRaises(ValueError):
            pareto_mask([[7, float('nan'), -3]])


if __name__ == '__main__':
    unittest.main()
