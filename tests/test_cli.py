"""Verify workshop-alert-channel-failover through the installed command."""
import json
import subprocess
import tempfile
import unittest
from pathlib import Path


class CommandTests(unittest.TestCase):
    """Compare command results with independently specified cases."""

    def test_examples(self):
        """Check valid outputs and diagnostic failures through JSON and process status."""
        cases = [('failover', {'branch': 'central', 'branches': {'central': 17, 'hill': 18}, 'notice': {'text': 'Check printer', 'attachment': {'name': 'report.txt', 'content': 'Sensor OK'}}, 'senders': [{'id': 'other', 'branches': ['hill'], 'quota': 1}, {'id': 'A', 'branches': ['central'], 'quota': 0}, {'id': 'B', 'branches': ['central'], 'quota': 2}]}, {'attempts': [{'sender': 'A', 'status': 'quota_exhausted'}, {'sender': 'B', 'status': 'sent'}], 'deliveries': [{'sender': 'B', 'topic': 17, 'text': 'Check printer', 'attachment': {'name': 'report.txt', 'content': 'Sensor OK'}}]}, None), ('duplicate exhausted sender', {'branch': 'central', 'branches': {'central': 17, 'hill': 18}, 'notice': {'text': 'Check printer', 'attachment': {'name': 'report.txt', 'content': 'Sensor OK'}}, 'senders': [{'id': 'other', 'branches': ['hill'], 'quota': 1}, {'id': 'A', 'branches': ['central'], 'quota': 0}, {'id': 'A', 'branches': ['central'], 'quota': 0}, {'id': 'B', 'branches': ['central'], 'quota': 2}]}, {'attempts': [{'sender': 'A', 'status': 'quota_exhausted'}, {'sender': 'B', 'status': 'sent'}], 'deliveries': [{'sender': 'B', 'topic': 17, 'text': 'Check printer', 'attachment': {'name': 'report.txt', 'content': 'Sensor OK'}}]}, None), ('unavailable', {'branch': 'central', 'branches': {'central': 17, 'hill': 18}, 'notice': {'text': 'Check printer', 'attachment': {'name': 'report.txt', 'content': 'Sensor OK'}}, 'senders': []}, {'attempts': [], 'deliveries': [], 'error': 'no sender available for branch'}, None)]
        with tempfile.TemporaryDirectory() as work:
            scenario = Path(work) / "scenario.json"
            for name, payload, expected, diagnostic in cases:
                with self.subTest(case=name):
                    scenario.write_text(json.dumps(payload), encoding="utf-8")
                    result = subprocess.run(["workshop-alert-channel-failover", scenario], capture_output=True,
                                            text=True, timeout=8)
                    if diagnostic is None:
                        self.assertEqual(result.returncode, 0, result.stderr)
                        self.assertEqual(json.loads(result.stdout), expected)
                    else:
                        self.assertEqual(result.returncode, 2)
                        self.assertEqual(result.stdout, "")
                        self.assertIn(diagnostic, result.stderr)
