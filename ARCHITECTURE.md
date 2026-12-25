# Architecture

## Data flow

`ipaddress.ip_network(..., strict=False)` normalizes CIDR input. `describe_network()` reports address bounds; `subnet_plan()` computes indexed preview ranges using integer arithmetic. `write_report()` replaces a file after a temporary write.

## Runtime and trust boundaries

Python 3.10+; standard library only. Run from repository root; no package installation for application runtime.

Address boundaries include the entire range, not necessarily assignable host addresses. This tool performs no packet scanning or discovery. Output replacement is intentional; use a destination you control.

## Verification

Check IPv4 boundaries, a huge IPv6 range with a direct offset, invalid prefix and preservation of destination on failure.

See [technical guide](docs/technical-guide.md) and [security policy](SECURITY.md).
