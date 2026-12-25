import unittest

from main import subnet_plan


class SubnetOffsetTests(unittest.TestCase):
    def test_jumps_to_last_ipv6_subnet_without_iteration(self):
        offset = (1 << 64) - 1
        report = subnet_plan("2001:db8::/32", 96, 16, offset)
        self.assertEqual(report["subnet_offset"], offset)
        self.assertIsNone(report["subnet_next_offset"])
        self.assertEqual([row["network"] for row in report["subnet_preview"]],
                         ["2001:db8:ffff:ffff:ffff:ffff::/96"])

    def test_next_offset_resumes_the_preview_without_overlap(self) -> None:
        first = subnet_plan("192.0.2.0/24", 26, 3)
        self.assertEqual(first["subnet_next_offset"], 3)
        final = subnet_plan("192.0.2.0/24", 26, 3, first["subnet_next_offset"])
        self.assertEqual([row["network"] for row in final["subnet_preview"]], ["192.0.2.192/26"])
        self.assertIsNone(final["subnet_next_offset"])

    def test_rejects_offset_outside_network(self):
        for offset in (-1, 4):
            with self.subTest(offset=offset), self.assertRaises(ValueError):
                subnet_plan("192.0.2.0/24", 26, 2, offset)
