"""Regression coverage for interrupted result exports and identity drift."""
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
from retro_screen_resume import checkpoint, export_results


class ResumeTests(unittest.TestCase):
    def test_rebuild_preserves_prior_results_after_partial_export(self):
        with tempfile.TemporaryDirectory() as name:
            out = Path(name)
            for cid, smiles in [('a', 'CC'), ('b', 'CCC')]:
                checkpoint(out, dict(candidate_id=cid, smiles=smiles,
                                     status='not_found', solved=0, steps=None,
                                     error='', elapsed_s=1), [])
            (out / 'results.csv').write_text('interrupted')
            rows = export_results(out, {'a': 'CC', 'b': 'CCC'})
            self.assertEqual(set(rows), {'a', 'b'})
            before = (out / 'results.csv').read_bytes()
            export_results(out, {'a': 'CC', 'b': 'CCC'})
            self.assertEqual(before, (out / 'results.csv').read_bytes())

    def test_rejects_changed_candidate_and_wrong_route(self):
        with tempfile.TemporaryDirectory() as name:
            out = Path(name)
            row = dict(candidate_id='a', smiles='CC', status='solved',
                       solved=1, steps=1, error='', elapsed_s=1)
            checkpoint(out, row, [{'smiles': 'CCC'}])
            with self.assertRaisesRegex(ValueError, 'identity'):
                export_results(out, {'a': 'CO'})
            with self.assertRaisesRegex(ValueError, 'Route root'):
                export_results(out, {'a': 'CC'})

    def test_solved_requires_route_payload(self):
        with tempfile.TemporaryDirectory() as name:
            out = Path(name)
            checkpoint(out, dict(candidate_id='a', smiles='CC', status='solved'), [])
            with self.assertRaisesRegex(ValueError, 'payload'):
                export_results(out, {'a': 'CC'})


if __name__ == '__main__':
    unittest.main()
