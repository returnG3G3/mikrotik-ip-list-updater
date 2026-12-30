#!/usr/bin/env python3
"""Fetch, validate, and publish the IPdeny Hungary IPv4 list."""

from __future__ import annotations

import ipaddress
import urllib.request
from pathlib import Path

SOURCE_URL = "https://www.ipdeny.com/ipblocks/data/countries/hu.zone"
MIN_ENTRIES = 500
LIST_NAME = "HUNGARY_IPs"
STAGING_LIST = "HUNGARY_IPs-next"
LIST_COMMENT = "Auto_HU_Block"
ROOT = Path(__file__).resolve().parent.parent


def parse_feed(data: bytes) -> list[ipaddress.IPv4Network]:
    text = data.decode("ascii")
    networks: list[ipaddress.IPv4Network] = []
    seen: set[ipaddress.IPv4Network] = set()

    for line_number, raw_line in enumerate(text.splitlines(), start=1):
        line = raw_line.strip()
        if not line or line.startswith("#"):
            continue
        try:
            network = ipaddress.ip_network(line, strict=True)
        except ValueError as error:
            raise ValueError(f"Invalid CIDR on line {line_number}: {line!r}") from error
        if not isinstance(network, ipaddress.IPv4Network):
            raise ValueError(f"Expected IPv4 CIDR on line {line_number}: {line!r}")
        if network not in seen:
            networks.append(network)
            seen.add(network)

    if len(networks) < MIN_ENTRIES:
        raise ValueError(f"Feed contains only {len(networks)} unique IPv4 networks")
    return networks


def render_routeros(networks: list[ipaddress.IPv4Network]) -> str:
    lines = [
        "# Generated from the public IPdeny Hungary IPv4 feed.",
        "# Import this file in RouterOS to refresh the managed address-list.",
        f'/ip firewall address-list remove [find list="{STAGING_LIST}" comment="{LIST_COMMENT}"]',
    ]
    lines.extend(
        f'/ip firewall address-list add list="{STAGING_LIST}" address="{network}" comment="{LIST_COMMENT}"'
        for network in networks
    )
    lines.extend(
        [
            f'/ip firewall address-list remove [find list="{LIST_NAME}" comment="{LIST_COMMENT}"]',
            f':foreach entry in=[/ip firewall address-list find list="{STAGING_LIST}" comment="{LIST_COMMENT}"] do={{',
            "    :local address [/ip firewall address-list get $entry address]",
            f'    /ip firewall address-list add list="{LIST_NAME}" address=$address comment="{LIST_COMMENT}"',
            "}",
            f'/ip firewall address-list remove [find list="{STAGING_LIST}" comment="{LIST_COMMENT}"]',
            "",
        ]
    )
    return "\n".join(lines)


def main() -> None:
    request = urllib.request.Request(
        SOURCE_URL,
        headers={"User-Agent": "mikrotik-ip-list-updater/1.0"},
    )
    with urllib.request.urlopen(request, timeout=30) as response:
        if response.status != 200:
            raise RuntimeError(f"IPdeny returned HTTP {response.status}")
        source_data = response.read()

    networks = parse_feed(source_data)
    normalized_feed = "".join(f"{network}\n" for network in networks)
    (ROOT / "hu.zone").write_text(normalized_feed, encoding="ascii")
    (ROOT / "hungary.rsc").write_text(render_routeros(networks), encoding="ascii")
    print(f"Validated and wrote {len(networks)} Hungary IPv4 networks.")


if __name__ == "__main__":
    main()
