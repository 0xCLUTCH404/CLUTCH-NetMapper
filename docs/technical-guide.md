# Technical guide

## Prerequisites

Python 3.10+; standard library only. Run from repository root; no package installation for application runtime.

## Reproducible example

```sh
python src/main.py 192.0.2.0/24 --subnet-prefix 26 --limit 2 --offset 2
python src/main.py 2001:db8::/64 --output report.json
```

Check IPv4 boundaries, a huge IPv6 range with a direct offset, invalid prefix and preservation of destination on failure.

## Validation and CI

```sh
python -m unittest discover -v
python -m compileall -q src/main.py
python src/main.py --help
```

CI runs on Python 3.10 and 3.12, checks syntax, unit tests and CLI startup, and uses Ruff and Bandit for a focused static check. Bandit gates high severity findings with at least medium confidence; this does not establish that lower-severity findings are absent. No third-party Python runtime dependencies are declared.

## Operational limitations

Address boundaries include the entire range, not necessarily assignable host addresses. This tool performs no packet scanning or discovery. Output replacement is intentional; use a destination you control.

See [architecture](ARCHITECTURE.md), [security](../SECURITY.md) and [contribution workflow](../CONTRIBUTING.md).
