import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from log_report import summarize


class ReportEdgeTests(unittest.TestCase):
    def test_severity_fallback(self):
        report = summarize(['{"level":"","severity":"warn"}', '{"level":"info","severity":"fatal"}'])
        self.assertEqual(report['levels'], {'WARNING': 1, 'INFO': 1})

    def test_error_denominator(self):
        report = summarize(['', 'ERROR', 'fatal', 'critical', 'unknown', 'INFO'])
        self.assertEqual((report['records'], report['errors'], report['error_percent']), (5, 3, 60))

    def test_warning_does_not_fail_build(self):
        p = subprocess.run([sys.executable, 'log_report.py', '--fail-on-error'],
                           input='WARN slow', capture_output=True, text=True)
        self.assertEqual(p.returncode, 0)
        self.assertIn('0.00%', p.stdout)

    def test_missing_file(self):
        with tempfile.TemporaryDirectory() as folder:
            p = subprocess.run([sys.executable, 'log_report.py', str(Path(folder) / 'absent')],
                               capture_output=True, text=True)
        self.assertEqual(p.returncode, 2)
        self.assertNotIn('Traceback', p.stderr)
