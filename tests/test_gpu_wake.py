"""No live queue calls; exercise completion and failure delivery semantics."""
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
from wake_after_gpu import deliver, event


class WakeTests(unittest.TestCase):
    def test_only_terminal_or_exited_supervisor_triggers(self):
        self.assertIsNone(event({'status': 'running_batches'}, True))
        self.assertIsNone(event({'status': 'retry_wait'}, True))
        for status in ['complete', 'repair_required', 'allocation_limit_reached']:
            self.assertEqual(event({'status': status}, True), status)
        self.assertEqual(event({'status': 'running_batches'}, False), 'supervisor_exited')

    def test_delivery_receipt_and_ambiguous_timeout(self):
        with tempfile.TemporaryDirectory() as tmp:
            receipt = Path(tmp) / 'delivery.json'
            args = SimpleNamespace(plan=Path(tmp), thread='test-thread', codex='codex')
            def queued(command, **kwargs):
                self.assertEqual(json.loads(receipt.read_text())['status'], 'delivery_started')
                self.assertEqual(command[:4], ['codex', 'queue', '--thread', 'test-thread'])
                return SimpleNamespace(returncode=0, stdout='queued', stderr='')
            with patch('wake_after_gpu.subprocess.run', side_effect=queued):
                self.assertEqual(deliver(args, {'plan_id': 'test'}, 'complete', receipt)['status'], 'queued')
            with patch('wake_after_gpu.subprocess.run', side_effect=subprocess.TimeoutExpired('codex',120)) as run:
                self.assertEqual(deliver(args, {'plan_id': 'test'}, 'complete', receipt)['status'], 'delivery_unknown')
                self.assertEqual(run.call_count, 1)


if __name__ == '__main__':
    unittest.main()
