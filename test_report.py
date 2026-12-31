import json
import subprocess
import sys
import unittest
from log_report import summarize


class LogTests(unittest.TestCase):
    def test_empty(self):
        self.assertEqual(summarize([' ', ''])['error_percent'], 0)

    def test_boundaries(self):
        result = summarize(['info ERROR', 'errors', 'warn', '[warning]'])
        self.assertEqual(result['levels'], {'INFO': 1, 'UNKNOWN': 1, 'WARNING': 2})

    def test_structured(self):
        data = summarize(['{"level":"info","message":"error"}', '{"severity":"Fatal"}', '{oops ERROR'])
        self.assertEqual(data['error_percent'], 33.33)
        self.assertEqual(data['levels']['UNKNOWN'], 1)

    def test_stream(self):
        self.assertEqual(summarize('CRITICAL' for _ in range(10000))['errors'], 10000)

    def test_cli(self):
        p = subprocess.run([sys.executable, 'log_report.py', '--fail-on-error', '--json'],
                           input='ERROR private message', capture_output=True, text=True)
        self.assertEqual(p.returncode, 1)
        self.assertNotIn('private', p.stdout)
        self.assertEqual(json.loads(p.stdout)['errors'], 1)

    def test_error_rate_quality_gate(self):
        for threshold, expected in [('25', 0), ('24.99', 1), ('100', 0), ('NaN', 2), ('101', 2), ('-1', 2)]:
            p = subprocess.run([sys.executable, 'log_report.py', '--max-error-percent', threshold],
                               input='ERROR\nINFO\nINFO\nINFO\n', text=True, capture_output=True)
            self.assertEqual(p.returncode, expected, threshold)
        p = subprocess.run([sys.executable, 'log_report.py', '--max-error-percent', '33.33'],
                           input='ERROR\nINFO\nINFO\n', text=True, capture_output=True)
        self.assertEqual(p.returncode, 1)


    def test_cli_compares_unrounded_thresholds(self):
        for threshold, expected in [('24.9999999999999999999999999999', 1),
                                    ('25.0000000000000000000000000001', 0),
                                    ('1e-100000000', 1)]:
            with self.subTest(threshold=threshold):
                result = subprocess.run(
                    [sys.executable, 'log_report.py', '--max-error-percent', threshold],
                    input='ERROR\nINFO\nINFO\nINFO\n', capture_output=True, text=True, timeout=5
                )
                self.assertEqual(result.returncode, expected)
