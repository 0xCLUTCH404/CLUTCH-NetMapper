import unittest

from main import subnet_plan


class SubnetOffsetTests(unittest.TestCase):
    def test_jumps_to_last_ipv6_subnet_without_iteration(self):
        offset = (1 << 64) - 1
        report = subnet_plan("2001:db8::/32", 96, 16, offset)
        self.assertEqual(report["subnet_offset"], offset)
        self.assertEqual([row["network"] for row in report["subnet_preview"]],
                         ["2001:db8:ffff:ffff:ffff:ffff::/96"])

    def test_rejects_offset_outside_network(self):
        for offset in (-1, 4):
            with self.subTest(offset=offset), self.assertRaises(ValueError):
                subnet_plan("192.0.2.0/24", 26, 2, offset)
