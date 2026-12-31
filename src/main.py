import argparse
import ipaddress
import json
import tempfile
from pathlib import Path


Network = ipaddress.IPv4Network | ipaddress.IPv6Network


def describe_network(network: Network) -> dict[str, str | int]:
    return {
        "network": str(network),
        "addresses": network.num_addresses,
        "first": str(network.network_address),
        "last": str(network.broadcast_address),
    }


def parse_network(cidr: str, *, strict: bool) -> Network:
    if "%" in cidr:
        raise ValueError("CIDRs must not include an IPv6 scope identifier")
    return ipaddress.ip_network(cidr, strict=strict)


def describe(cidr: str, *, strict: bool = False) -> dict[str, str | int]:
    return describe_network(parse_network(cidr, strict=strict))


def subnet_plan(cidr: str, prefix: int, limit: int, offset: int | None = None, *, strict: bool = False) -> dict:
    network = parse_network(cidr, strict=strict)
    if not network.prefixlen <= prefix <= network.max_prefixlen:
        raise ValueError(f"subnet prefix must be between {network.prefixlen} and {network.max_prefixlen}")
    if not 1 <= limit <= 1024:
        raise ValueError("subnet preview limit must be between 1 and 1024")
    total = 1 << (prefix - network.prefixlen)
    start = 0 if offset is None else offset
    if not 0 <= start < total:
        raise ValueError(f"subnet offset must be between 0 and {total - 1}")
    base = int(network.network_address)
    size = 1 << (network.max_prefixlen - prefix)
    stop = min(start + limit, total)
    return {
        **describe_network(network),
        "subnet_prefix": prefix,
        "subnet_total": total,
        "subnet_next_offset": stop if stop < total else None,
        **({"subnet_offset": start} if offset is not None else {}),
        "subnet_preview": [
            describe_network(type(network)((base + index * size, prefix)))
            for index in range(start, stop)
        ],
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


def decimal_integers(value: object) -> object:
    if type(value) is int:
        return str(value)
    if isinstance(value, dict):
        return {key: decimal_integers(item) for key, item in value.items()}
    if isinstance(value, list):
        return [decimal_integers(item) for item in value]
    return value


def main() -> None:
    parser = argparse.ArgumentParser(description="Describe IPv4 or IPv6 networks without scanning.")
    parser.add_argument("cidr")
    parser.add_argument("--strict", action="store_true", help="Reject CIDRs with nonzero host bits")
    parser.add_argument("--subnet-prefix", type=int, help="Plan subdivisions with this prefix length")
    parser.add_argument("--limit", type=int, help="Number of preview rows, from 1 to 1024 (default: 16)")
    parser.add_argument("--offset", type=int, help="Zero-based index of the first subnet in the preview")
    parser.add_argument("--contains", action="append", type=ipaddress.ip_address, metavar="ADDRESS",
                        help="Check if an address belongs to the input network (repeatable)")
    parser.add_argument("--output", help="Write the JSON report to this file (use - for stdout)")
    parser.add_argument("--decimal-strings", action="store_true",
                        help="Write integers as strings for consumers with limited numeric precision")
    args = parser.parse_args()
    try:
        if args.subnet_prefix is None:
            if args.limit is not None:
                parser.error("--limit requires --subnet-prefix")
            if args.offset is not None:
                parser.error("--offset requires --subnet-prefix")
            result = describe(args.cidr, strict=args.strict)
        else:
            limit = 16 if args.limit is None else args.limit
            result = subnet_plan(args.cidr, args.subnet_prefix, limit, args.offset, strict=args.strict)
    except ValueError as exc:
        parser.error(str(exc))

    if args.contains:
        network = ipaddress.ip_network(result["network"])
        result["membership"] = [
            {"address": str(address), "in_network": address in network}
            for address in args.contains
        ]
    report = json.dumps(decimal_integers(result) if args.decimal_strings else result, indent=2)
    if args.output in (None, "-"):
        print(report)
        return
    try:
        write_report(Path(args.output), report + "\n")
    except OSError as exc:
        parser.exit(1, f"Could not write report: {exc}\n")


if __name__ == "__main__":
    main()
