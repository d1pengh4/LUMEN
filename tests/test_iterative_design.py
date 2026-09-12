"""Behavior checks for the campaign's selection and structural edits."""
import sys
import unittest
from pathlib import Path

import pandas as pd
from rdkit import Chem

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src/generation"))
from iterative_design import canonical, diverse_pareto, edits, enumerate_templates


class DesignCampaign(unittest.TestCase):
    def test_templates_are_valid_and_identity_unique_after_normalization(self):
        rows = list(enumerate_templates())
        self.assertEqual(len(rows), 214)
        self.assertTrue(all(canonical(s) for s, _, _ in rows))

    def test_mutations_are_valid_and_keep_one_component(self):
        parent = canonical('Cc1ccc(Cl)cc1')
        products = list(edits(parent))
        self.assertTrue(products)
        for smiles, _ in products:
            self.assertNotEqual(smiles, parent)
            self.assertEqual(len(Chem.GetMolFrags(Chem.MolFromSmiles(smiles))), 1)

    def test_pareto_keeps_tradeoff_and_rejects_dominated_candidate(self):
        table = pd.DataFrame([
            ['A', 'CCO', 6., .7, 3., 2],
            ['B', 'c1ccccc1', 5., .6, 4., 3],
            ['C', 'CC(=O)O', 5.5, .8, 2., 1]],
            columns=['candidate_id', 'smiles', 'pred_pchembl', 'qed', 'sa_score', 'rot_bonds'])
        result = diverse_pareto(table, 2)
        self.assertEqual(set(result.candidate_id), {'A', 'C'})


if __name__ == '__main__':
    unittest.main()
