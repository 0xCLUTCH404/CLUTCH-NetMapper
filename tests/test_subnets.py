import unittest

from main import subnet_plan


class SubnetTests(unittest.TestCase):
    def test_ipv4_uses_network_boundaries_and_previews_in_address_order(self) -> None:
        plan = subnet_plan("192.0.2.23/24", 26, 3)
        self.assertEqual(plan["network"], "192.0.2.0/24")
        self.assertEqual(plan["subnet_total"], 4)
        self.assertEqual([row["network"] for row in plan["subnet_preview"]], [
            "192.0.2.0/26", "192.0.2.64/26", "192.0.2.128/26",
        ])
        self.assertEqual(plan["subnet_preview"][2]["last"], "192.0.2.191")

    def test_ipv6_preview_does_not_materialize_the_range(self) -> None:
        plan = subnet_plan("::/0", 128, 2)
        self.assertEqual(plan["subnet_total"], 2**128)
        self.assertEqual([row["network"] for row in plan["subnet_preview"]], ["::/128", "::1/128"])

    def test_equal_prefix_and_invalid_parameters(self) -> None:
        plan = subnet_plan("2001:db8::/64", 64, 16)
        self.assertEqual(plan["subnet_total"], 1)
        self.assertEqual(len(plan["subnet_preview"]), 1)
        for prefix, limit in ((23, 16), (33, 16), (24, 0), (24, 1025)):
            with self.subTest(prefix=prefix, limit=limit):
                with self.assertRaises(ValueError):
                    subnet_plan("192.0.2.0/24", prefix, limit)
