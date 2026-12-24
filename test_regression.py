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
