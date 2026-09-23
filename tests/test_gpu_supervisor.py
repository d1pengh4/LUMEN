"""Offline supervision tests: backoff, recovery, and non-transient failure handling."""
import argparse
import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch, Mock

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
import supervise_checkpointed_gpu as supervisor


class SupervisorTests(unittest.TestCase):
    def test_dns_transport_failure_is_recoverable_but_identity_failure_is_not(self):
        self.assertTrue(supervisor.transient('NameResolutionError: Failed to resolve host'))
        self.assertTrue(supervisor.transient('[Errno 8] nodename nor servname provided'))
        self.assertTrue(supervisor.transient(
            "[colab] Session 'lumen-benchmark-v3' appears to be lost (404/401). Cleaning up."))
        self.assertTrue(supervisor.transient('TimeoutError: Timeout waiting for output'))
        self.assertTrue(supervisor.transient(
            'WebSocketConnectionClosedException: Connection is already closed.'))
        self.assertTrue(supervisor.transient(
            "SSLError(SSLEOFError(8, '[SSL: UNEXPECTED_EOF_WHILE_READING] EOF occurred'))"))
        self.assertFalse(supervisor.transient('ValueError: Checkpoint input/protocol mismatch'))

    def args(self, root):
        return argparse.Namespace(plan=root, campaign=root, output=root / 'export',
                                  session='dedicated-test', rdkit_version='2026.03.6')

    def test_allocation_cap_stops_without_launch_or_export(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            args = self.args(root)
            args.max_allocation_attempts = 1
            with patch.object(supervisor, 'load_plan', return_value={'plan_id': 'test'}), \
                 patch.object(supervisor, 'cached', return_value=({}, None)), \
                 patch.object(supervisor, 'next_batch', return_value=({'key': 'controls_020'}, 'pending')), \
                 patch.object(supervisor, 'shell_cli', side_effect=[
                     (0, 'No active sessions'), (1, '503 Service Unavailable'),
                     (0, 'No active sessions')]) as cli, \
                 patch.object(supervisor.time, 'sleep'), \
                 patch.object(supervisor, 'export_evidence') as export:
                supervisor.supervise(args)
                export.assert_not_called()
                self.assertEqual(sum(c.args[0] == 'new' for c in cli.call_args_list), 1)
            state = json.loads((root / 'supervision/state.json').read_text())
            self.assertEqual(state['status'], 'allocation_limit_reached')
            self.assertEqual(state['allocation_attempts'], 1)

    def test_503_retries_then_runs_exports_and_confirms_release(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            responses = [(0, 'No active sessions'), (1, '503 Service Unavailable'),
                         (0, 'No active sessions'), (0, 'READY'), (0, 'environment'),
                         (0, 'No active sessions')]
            with patch.object(supervisor, 'load_plan', return_value={'plan_id': 'test'}), \
                 patch.object(supervisor, 'cached', return_value=({}, {'rdkit_version': '2026.03.6'})), \
                 patch.object(supervisor, 'next_batch', side_effect=[({'key': 'controls_015'}, 'pending'),
                                                                    ({'key': 'controls_015'}, 'pending'),
                                                                    (None, 'scores_complete')]), \
                 patch.object(supervisor, 'shell_cli', side_effect=responses) as cli, \
                 patch.object(supervisor.time, 'sleep') as sleep, \
                 patch.object(supervisor.subprocess, 'run', return_value=Mock(returncode=0)), \
                 patch.object(supervisor, 'export_evidence', return_value={'plan_id': 'test'}) as export:
                supervisor.supervise(self.args(root))
                self.assertEqual(sleep.call_count, 6)
                self.assertEqual(sum(call.args[0] == 'new' for call in cli.call_args_list), 2)
                export.assert_called_once()
            state = json.loads((root / 'supervision/state.json').read_text())
            self.assertEqual(state['status'], 'complete')
            self.assertTrue(state['session_released'])

    def test_quota_contention_retries_until_slot_frees(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            responses = [(0, 'No active sessions'),
                         (1, 'TooManyAssignmentsError: Precondition Failed'),
                         (0, 'No active sessions'), (0, 'READY'), (0, 'environment'),
                         (0, 'No active sessions')]
            with patch.object(supervisor, 'load_plan', return_value={'plan_id': 'test'}), \
                 patch.object(supervisor, 'cached', return_value=({}, {'rdkit_version': '2026.03.6'})), \
                 patch.object(supervisor, 'next_batch', side_effect=[({'key': 'controls_015'}, 'pending'),
                                                                    ({'key': 'controls_015'}, 'pending'),
                                                                    (None, 'scores_complete')]), \
                 patch.object(supervisor, 'shell_cli', side_effect=responses) as cli, \
                 patch.object(supervisor.time, 'sleep') as sleep, \
                 patch.object(supervisor.subprocess, 'run', return_value=Mock(returncode=0)), \
                 patch.object(supervisor, 'export_evidence', return_value={'plan_id': 'test'}) as export:
                supervisor.supervise(self.args(root))
                self.assertEqual(sleep.call_count, 6)
                self.assertEqual(sum(call.args[0] == 'new' for call in cli.call_args_list), 2)
                export.assert_called_once()
            state = json.loads((root / 'supervision/state.json').read_text())
            self.assertEqual(state['status'], 'complete')
            self.assertTrue(state['session_released'])

    def test_unidentified_assignment_retries_then_clears(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            responses = [(0, 'Sessions: [?] unknown-endpoint'),
                         (0, 'Sessions: [?] unknown-endpoint'),
                         (0, 'No active sessions'), (0, 'READY'), (0, 'environment'),
                         (0, 'No active sessions')]
            with patch.object(supervisor, 'load_plan', return_value={'plan_id': 'test'}), \
                 patch.object(supervisor, 'cached', return_value=({}, {'rdkit_version': '2026.03.6'})), \
                 patch.object(supervisor, 'next_batch', side_effect=[({'key': 'controls_015'}, 'pending')] * 3 +
                                                                    [(None, 'scores_complete')]), \
                 patch.object(supervisor, 'shell_cli', side_effect=responses) as cli, \
                 patch.object(supervisor.time, 'sleep') as sleep, \
                 patch.object(supervisor.subprocess, 'run', return_value=Mock(returncode=0)), \
                 patch.object(supervisor, 'export_evidence', return_value={'plan_id': 'test'}) as export:
                supervisor.supervise(self.args(root))
                self.assertEqual(sleep.call_count, 18)
                self.assertEqual(sum(call.args[0] == 'new' for call in cli.call_args_list), 1)
                export.assert_called_once()

    def test_persistent_unidentified_assignment_still_stops(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            with patch.object(supervisor, 'load_plan', return_value={'plan_id': 'test'}), \
                 patch.object(supervisor, 'cached', return_value=({}, None)), \
                 patch.object(supervisor, 'next_batch', return_value=({'key': 'smoke_000'}, 'pending')), \
                 patch.object(supervisor, 'shell_cli', return_value=(0, 'Sessions: [?] unknown')), \
                 patch.object(supervisor.time, 'sleep'):
                with self.assertRaisesRegex(RuntimeError, 'Unidentified server assignment persists'):
                    supervisor.supervise(self.args(root))

    def test_permission_failure_is_not_retried_as_capacity_shortage(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            with patch.object(supervisor, 'load_plan', return_value={'plan_id': 'test'}), \
                 patch.object(supervisor, 'cached', return_value=({}, None)), \
                 patch.object(supervisor, 'next_batch', return_value=({'key': 'smoke_000'}, 'pending')), \
                 patch.object(supervisor, 'shell_cli', side_effect=[(0, 'No active sessions'), (1, '403 Forbidden')]), \
                 patch.object(supervisor.time, 'sleep') as sleep:
                with self.assertRaisesRegex(RuntimeError, '403'):
                    supervisor.supervise(self.args(root))
                sleep.assert_not_called()


if __name__ == '__main__':
    unittest.main()
