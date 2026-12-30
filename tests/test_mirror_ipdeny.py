import ipaddress
import unittest

from scripts.mirror_ipdeny import parse_feed, render_routeros


class ParseFeedTests(unittest.TestCase):
    def test_normalizes_and_deduplicates_networks(self):
        data = b"10.0.0.0/8\n10.0.0.0/8\n# comment\n" + b"".join(
            f"198.{18 + index // 256}.{index % 256}.0/24\n".encode("ascii")
            for index in range(499)
        )

        networks = parse_feed(data)

        self.assertEqual(len(networks), 500)
        self.assertEqual(networks[0], ipaddress.ip_network("10.0.0.0/8"))

    def test_rejects_malformed_or_non_ipv4_lines(self):
        with self.assertRaisesRegex(ValueError, "Invalid CIDR"):
            parse_feed(b"not-a-network\n")
        with self.assertRaisesRegex(ValueError, "Expected IPv4"):
            parse_feed(b"2001:db8::/32\n")

    def test_rejects_unexpectedly_small_feed(self):
        with self.assertRaisesRegex(ValueError, "only 1"):
            parse_feed(b"192.0.2.0/24\n")


class RenderRouterosTests(unittest.TestCase):
    def test_stages_entries_before_replacing_managed_list(self):
        script = render_routeros(
            [ipaddress.ip_network("192.0.2.0/24"), ipaddress.ip_network("198.51.100.0/24")]
        )

        self.assertLess(
            script.index('list="HUNGARY_IPs-next" address="192.0.2.0/24"'),
            script.index('remove [find list="HUNGARY_IPs"'),
        )
        self.assertIn('list="HUNGARY_IPs" address=$address comment="Auto_HU_Block"', script)
        self.assertTrue(script.endswith("\n"))


if __name__ == "__main__":
    unittest.main()
