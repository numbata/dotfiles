import json
import os
from pathlib import Path
import subprocess
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]


class ReminderTest(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name).resolve()
        self.log = self.root / 'calls.jsonl'
        self.env = dict(os.environ, HOME=str(self.root), PATH=str(self.root) + ':/usr/bin:/bin', MOCK_LOG=str(self.log))
        template = (ROOT / 'home/run_after_90_enable_update_reminder.sh.tmpl').read_text()
        # Exercise the macOS branch; template rendering is also checked with chezmoi.
        self.script = self.root / 'reminder.sh'
        self.script.write_text('\n'.join(line for line in template.splitlines() if not line.startswith('{{')))
        mock = self.root / 'launchctl'
        mock.write_text('#!' + os.sys.executable + '\n' + r"""
import json, os, sys
with open(os.environ['MOCK_LOG'], 'a') as f:
    f.write(json.dumps(sys.argv[1:]) + '\n')
if sys.argv[1] == os.environ.get('FAIL_COMMAND'):
    sys.exit(5)
""")
        mock.chmod(0o755)

    def run_hook(self):
        return subprocess.run(['/bin/bash', str(self.script)], env=self.env, capture_output=True, text=True)

    def calls(self):
        return [json.loads(line)[0] for line in self.log.read_text().splitlines()]

    def test_gui_loads_reminder(self):
        result = self.run_hook()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(self.calls(), ['print', 'bootout', 'bootstrap'])

    def test_no_gui_defers_without_unloading(self):
        self.env['FAIL_COMMAND'] = 'print'
        result = self.run_hook()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(self.calls(), ['print'])
        self.assertIn('deferred', result.stderr)

    def test_scheduler_failure_does_not_abort_setup(self):
        self.env['FAIL_COMMAND'] = 'bootstrap'
        result = self.run_hook()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(self.calls(), ['print', 'bootout', 'bootstrap'])
        self.assertIn('retry', result.stderr)
