import ipaddress,sys,json
def describe(cidr):
 n=ipaddress.ip_network(cidr,strict=False);return dict(network=str(n),addresses=n.num_addresses,first=str(n.network_address),last=str(n.broadcast_address))
if __name__=='__main__': print(json.dumps(describe(sys.argv[1]),indent=2))
