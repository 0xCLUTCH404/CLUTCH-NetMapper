import json
import subprocess
import sys
from pathlib import Path
import unittest
from main import describe

class NetworkTests(unittest.TestCase):
    def test_ipv4(self):
        result=describe("192.0.2.17/24")
        self.assertEqual(result["network"],"192.0.2.0/24")
        self.assertEqual(result["addresses"],256)
    def test_ipv6(self):
        self.assertEqual(describe("2001:db8::/126")["addresses"],4)
    def test_invalid(self):
        with self.assertRaises(ValueError):
            describe("invalid")

    def test_address_membership_uses_the_parent_network(self):
        result = subprocess.run(
            [sys.executable, str((Path(__file__).resolve().parents[1] / "src" / "main.py")), "2001:db8::1/126",
             "--subnet-prefix", "128", "--limit", "1", "--decimal-strings",
             "--contains", "2001:db8::3", "--contains", "2001:db8::4",
             "--contains", "192.0.2.1"],
            capture_output=True, text=True, timeout=10,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(json.loads(result.stdout)["membership"], [
            {"address": "2001:db8::3", "in_network": True},
            {"address": "2001:db8::4", "in_network": False},
            {"address": "192.0.2.1", "in_network": False},
        ])

    def test_strict_cli_rejects_host_bits(self):
        script = str((Path(__file__).resolve().parents[1] / "src" / "main.py"))
        for cidr, extra in (("192.0.2.17/24", []), ("2001:db8::1/126", ["--subnet-prefix", "128"])):
            with self.subTest(cidr=cidr):
                result = subprocess.run(
                    [sys.executable, script, cidr, "--strict", *extra],
                    capture_output=True, text=True, timeout=10,
                )
                self.assertEqual(result.returncode, 2)
                self.assertEqual(result.stdout, "")
                self.assertIn("host bits set", result.stderr)

    def test_rejects_scoped_cidr_in_both_modes(self):
        script = str((Path(__file__).resolve().parents[1] / "src" / "main.py"))
        for options in ([], ["--subnet-prefix", "128"]):
            result = subprocess.run(
                [sys.executable, script, "fe80::%eth0/64", *options],
                capture_output=True, text=True, timeout=10,
            )
            self.assertEqual(result.returncode, 2)
            self.assertEqual(result.stdout, "")
            self.assertIn("scope identifier", result.stderr)
