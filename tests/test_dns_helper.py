"""Run with: python3 -m unittest discover -s tests"""
import json
import os
from pathlib import Path
import subprocess
import tempfile
import unittest

SOURCE = Path(os.environ.get('DNS_HELPER_UNDER_TEST', str(Path(__file__).resolve().parents[1] / 'home/dot_config/wireguard/executable_dns-helper.sh')))


class DNSHelperTest(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.resolver = self.root / 'resolver'
        self.state = self.root / 'state.json'
        self.state.write_text(json.dumps({'Wi-Fi': [], 'Ethernet': ['9.9.9.9', '149.112.112.112']}))
        self.script = self.root / 'helper.sh'
        (self.root / 'dns.conf').write_text('domain=home.example\nnameserver=10.0.0.1\n')
        self.script.write_text(SOURCE.read_text().replace('resolver_dir=/etc/resolver', f'resolver_dir="{self.resolver}"'))
        mock = self.root / 'networksetup'
        mock.write_text('''#!/usr/bin/env python3
import json, os, sys
from pathlib import Path
p = Path(os.environ['MOCK_DNS_STATE'])
s = json.loads(p.read_text())
a = sys.argv[1:]
if a[0] == '-listallnetworkservices':
    print('An asterisk (*) denotes a disabled service.\\nWi-Fi\\nEthernet\\n*Disabled')
elif a[0] == '-getdnsservers':
    print('\\n'.join(s[a[1]]) if s[a[1]] else "There aren't any DNS Servers set on " + a[1] + '.')
elif a[0] == '-setdnsservers':
    s[a[1]] = [] if a[2:] == ['Empty'] else a[2:]
    p.write_text(json.dumps(s))
else:
    sys.exit(2)
''')
        mock.chmod(0o755)
        self.env = dict(os.environ, PATH=f'{self.root}:' + os.environ['PATH'], MOCK_DNS_STATE=str(self.state))

    def run_helper(self, action='add', dns='192.168.1.1,8.8.8.8'):
        return subprocess.run(['/bin/bash', str(self.script), action, dns], env=self.env, capture_output=True, text=True)

    def test_preserves_all_manual_servers_and_restores_dhcp(self):
        initial = json.loads(self.state.read_text())
        result = self.run_helper()
        self.assertEqual(result.returncode, 0, result.stderr)
        state = json.loads(self.state.read_text())
        self.assertEqual(state['Ethernet'], ['192.168.1.1', '8.8.8.8', '9.9.9.9', '149.112.112.112'])
        self.assertEqual(state['Wi-Fi'], ['192.168.1.1', '8.8.8.8'])
        result = self.run_helper('remove')
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(json.loads(self.state.read_text()), initial)

    def test_installs_persistent_home_resolver_and_is_idempotent(self):
        for _ in range(2):
            result = self.run_helper()
            self.assertEqual(result.returncode, 0, result.stderr)
        config = self.resolver / 'home.example'
        self.assertIn('nameserver 10.0.0.1\n', config.read_text())
        state = json.loads(self.state.read_text())
        self.assertEqual(state['Wi-Fi'], ['192.168.1.1', '8.8.8.8'])
        self.assertEqual(self.run_helper('remove').returncode, 0)
        self.assertTrue(config.exists())

    def test_other_vpn_uses_same_private_resolver(self):
        self.assertEqual(self.run_helper(dns='1.1.1.1').returncode, 0)
        self.assertIn('nameserver 10.0.0.1', (self.resolver / 'home.example').read_text())

    def test_without_dns_conf_no_resolver_is_installed(self):
        (self.root / 'dns.conf').unlink()
        self.assertEqual(self.run_helper().returncode, 0)
        self.assertFalse(self.resolver.exists())

    def test_invalid_dns_conf_is_rejected(self):
        (self.root / 'dns.conf').write_text('domain=../etc\nnameserver=10.0.0.1\n')
        original = self.state.read_text()
        self.assertNotEqual(self.run_helper().returncode, 0)
        self.assertEqual(self.state.read_text(), original)

    def test_config_without_trailing_newline_is_read(self):
        (self.root / 'dns.conf').write_text('domain=home.example\nnameserver=10.0.0.1')
        self.assertEqual(self.run_helper().returncode, 0)
        self.assertTrue((self.resolver / 'home.example').exists())

    def test_out_of_range_nameserver_is_rejected(self):
        (self.root / 'dns.conf').write_text('domain=home.example\nnameserver=999.0.0.1\n')
        self.assertNotEqual(self.run_helper().returncode, 0)

    def test_broken_config_does_not_block_disconnect_cleanup(self):
        self.assertEqual(self.run_helper().returncode, 0)
        (self.root / 'dns.conf').write_text('domain=../etc\nnameserver=x\n')
        self.assertEqual(self.run_helper('remove').returncode, 0)

    def test_conflicting_resolver_is_preserved_before_dns_changes(self):
        self.resolver.mkdir()
        config = self.resolver / 'home.example'
        config.write_text('nameserver 10.9.9.9\n')
        original = self.state.read_text()
        self.assertNotEqual(self.run_helper().returncode, 0)
        self.assertEqual(config.read_text(), 'nameserver 10.9.9.9\n')
        self.assertEqual(self.state.read_text(), original)

    def test_disconnect_cleans_service_disabled_after_connect(self):
        self.assertEqual(self.run_helper().returncode, 0)
        mock = self.root / 'networksetup'
        source = mock.read_text().replace("Wi-Fi\\nEthernet", "*Wi-Fi\\nEthernet")
        mock.write_text(source)
        self.assertEqual(self.run_helper('remove').returncode, 0)
        self.assertEqual(json.loads(self.state.read_text())['Wi-Fi'], [])

    def test_invalid_action_changes_nothing(self):
        original = self.state.read_text()
        self.assertNotEqual(self.run_helper('invalid').returncode, 0)
        self.assertEqual(self.state.read_text(), original)
        self.assertFalse(self.resolver.exists())


if __name__ == '__main__':
    unittest.main()
