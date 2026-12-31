import tempfile,unittest
from pathlib import Path
from studio_core import topology_analysis
class ResilienceTests(unittest.TestCase):
    def test_components_cycles_and_bridge(self):
        with tempfile.TemporaryDirectory() as d:
            p,q=Path(d)/"assets.csv",Path(d)/"edges.csv"
            p.write_text("address,name\n192.0.2.1,A\n192.0.2.2,B\n192.0.2.3,C\n198.51.100.1,D\n2001:db8::1,E\n")
            q.write_text("source,target,relationship\n192.0.2.1,192.0.2.2,link\n192.0.2.2,192.0.2.3,link\n192.0.2.3,192.0.2.1,link\n192.0.2.2,198.51.100.1,link\n198.51.100.1,192.0.2.2,reverse\n")
            r=topology_analysis(dict(inventory=p,relations=q))
            self.assertEqual(r.metrics,{"Components":2,"Isolated":1,"Articulation nodes":1,"Bridge links":1})
            b=next(x for x in r.rows if x["name"]=="B")
            self.assertEqual((b["neighbors"],b["cross_segment_neighbors"],b["articulation"]),(3,1,"Yes"))
            self.assertEqual(len(r.edges),1)
    def test_deep_chain_iterative(self):
        from ipaddress import IPv4Address
        with tempfile.TemporaryDirectory() as d:
            p,q=Path(d)/"assets.csv",Path(d)/"edges.csv"
            ips=[str(IPv4Address(0xc0000200+i)) for i in range(1200)]
            p.write_text("address,name\n"+"".join(f"{ip},N{i}\n" for i,ip in enumerate(ips)))
            q.write_text("source,target,relationship\n"+"".join(f"{a},{b},link\n" for a,b in zip(ips,ips[1:])))
            r=topology_analysis(dict(inventory=p,relations=q))
            self.assertEqual((r.metrics["Articulation nodes"],r.metrics["Bridge links"]),(1198,1199))
