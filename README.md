# MikroTik Hungary IP list mirror

This public repository mirrors the Hungary IPv4 CIDR feed from
[IPdeny](https://www.ipdeny.com/ipblocks/data/countries/hu.zone).

GitHub Actions refreshes the mirror daily at 03:17 UTC and can also be started
manually from the **Actions** tab. Each run validates every CIDR and refuses an
empty, invalid, or unexpectedly small feed (fewer than 500 unique networks)
before publishing. The repository contains:

- [`hu.zone`](hu.zone) — normalized plain-text CIDR list.
- [`hungary.rsc`](hungary.rsc) — RouterOS import script for the
  `HUNGARY_IPs` address list, using the `Auto_HU_Block` comment.
- [`router-install.rsc`](router-install.rsc) — installs a daily router-side
  fetch/import scheduler.

## Install on MikroTik

Copy `router-install.rsc` to the router and import it:

```routeros
/import file-name="router-install.rsc"
```

This creates and immediately runs `update-hungary-list`, then schedules it every
24 hours. The router fetches the plain public file over HTTPS, so no GitHub
account or access token is needed. The generated script stages the new entries,
then replaces entries in `HUNGARY_IPs` tagged with `Auto_HU_Block`; other
address-list entries are left untouched.

To run a refresh manually later:

```routeros
/system script run update-hungary-list
```

## Development

Run the local tests with:

```sh
python -m unittest discover -s tests
```

To fetch and regenerate the mirror locally:

```sh
python scripts/mirror_ipdeny.py
```
