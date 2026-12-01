"""Run with: python3 -m unittest discover -s tests"""
import os
from pathlib import Path
import subprocess
import tempfile
import unittest

SOURCE = Path(__file__).resolve().parents[1] / 'home/dot_local/bin/executable_vpnsetup'


class VPNSetupTest(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.home = Path(self.temp.name)
        mock = self.home / 'op'
        mock.write_text('''#!/usr/bin/env python3
import sys
a = sys.argv[1:]
if a[:2] == ['item', 'list']:
    print('[{"title": "wireguard-client-example"}, {"title": "wireguard-client-lab"}, '
          '{"title": "wireguard-client-../evil"}, {"title": "other-service-item"}]')
elif a[-1] == 'op://test-vault/wireguard-client-lab/lab.hosts':
    sys.exit(1)
else:
    sys.stdout.write('secret:' + a[-1] + ' __HOME__/x')
''')
        mock.chmod(0o755)
        self.env = dict(os.environ, HOME=str(self.home), VPNSETUP_VAULT='test-vault', PATH=f'{self.home}:' + os.environ['PATH'])
        self.wg = self.home / '.config/wireguard'

    def run_setup(self, *args):
        return subprocess.run(['python3', str(SOURCE), *args], env=self.env, capture_output=True, text=True)

    def test_installs_private_profiles_from_matching_items_only(self):
        result = self.run_setup()
        self.assertEqual(result.returncode, 0, result.stderr)
        conf = self.wg / 'example.conf'
        self.assertEqual(conf.read_text(), f'secret:op://test-vault/wireguard-client-example/example.conf {self.home}/x')
        self.assertEqual(conf.stat().st_mode & 0o777, 0o600)
        self.assertTrue((self.wg / 'example.hosts').exists())
        self.assertTrue((self.wg / 'lab.conf').exists())
        self.assertEqual(sorted(p.name for p in self.wg.iterdir()), ['example.conf', 'example.hosts', 'lab.conf'])

    def test_prefix_filters_by_name(self):
        self.assertEqual(self.run_setup('example').returncode, 0)
        self.assertEqual(sorted(p.name for p in self.wg.iterdir()), ['example.conf', 'example.hosts'])

    def test_requires_a_vault(self):
        del self.env['VPNSETUP_VAULT']
        self.assertNotEqual(self.run_setup().returncode, 0)

    def test_fails_when_nothing_matches(self):
        self.assertNotEqual(self.run_setup('nope').returncode, 0)


if __name__ == '__main__':
    unittest.main()
