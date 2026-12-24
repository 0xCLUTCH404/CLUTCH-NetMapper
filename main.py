import ipaddress,sys,json
def describe(cidr):
 n=ipaddress.ip_network(cidr,strict=False);return dict(network=str(n),addresses=n.num_addresses,first=str(n.network_address),last=str(n.broadcast_address))
if __name__ == '__main__':
 import argparse
 parser = argparse.ArgumentParser(description='Describe IPv4 or IPv6 networks without scanning.')
 parser.add_argument('cidr')
 parser.add_argument('--output', type=argparse.FileType('w', encoding='utf-8'), default=sys.stdout)
 args = parser.parse_args()
 try:
  result = describe(args.cidr)
 except ValueError as exc:
  parser.error(str(exc))
 print(json.dumps(result, indent=2), file=args.output)
