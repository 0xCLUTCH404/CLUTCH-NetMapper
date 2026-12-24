import argparse
import ipaddress
import json
import tempfile
from pathlib import Path


def describe(cidr: str) -> dict[str, str | int]:
    network = ipaddress.ip_network(cidr, strict=False)
    return {
        "network": str(network),
        "addresses": network.num_addresses,
        "first": str(network.network_address),
        "last": str(network.broadcast_address),
    }


def write_report(destination: Path, report: str) -> None:
    temporary_path = None
    try:
        with tempfile.NamedTemporaryFile(
            mode="w", encoding="utf-8", dir=destination.parent, delete=False
        ) as stream:
            temporary_path = Path(stream.name)
            stream.write(report)
        temporary_path.replace(destination)
        temporary_path = None
    finally:
        if temporary_path is not None:
            temporary_path.unlink(missing_ok=True)


def main() -> None:
    parser = argparse.ArgumentParser(description="Describe IPv4 or IPv6 networks without scanning.")
    parser.add_argument("cidr")
    parser.add_argument("--output", help="Write the JSON report to this file (use - for stdout)")
    args = parser.parse_args()
    try:
        result = describe(args.cidr)
    except ValueError as exc:
        parser.error(str(exc))

    report = json.dumps(result, indent=2)
    if args.output in (None, "-"):
        print(report)
        return
    try:
        write_report(Path(args.output), report + "\n")
    except OSError as exc:
        parser.exit(1, f"Could not write report: {exc}\n")


if __name__ == "__main__":
    main()
