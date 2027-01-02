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


class TopologyDriftTests(unittest.TestCase):
    def test_direction_label_normalization_and_names(self):
        from studio_core import compare_topologies
        with tempfile.TemporaryDirectory() as d:
            root=Path(d); a,b,p,q=[root/name for name in ("before.csv","after.csv","links-before.csv","links-after.csv")]
            a.write_text("address,name\n192.0.2.1,Old gateway\n192.0.2.2,Host\n2001:0db8::1,Server\n")
            b.write_text("address,name\n192.0.2.1,New gateway\n192.0.2.2,Host\n2001:db8::1,Server\n")
            p.write_text("source,target,relationship\n192.0.2.1,2001:0db8::1,link\n192.0.2.1,192.0.2.2,old label\n192.0.2.2,2001:db8::1,route\n")
            q.write_text("source,target,relationship\n192.0.2.1,2001:db8::1,link\n192.0.2.1,192.0.2.2,new label\n2001:db8::1,192.0.2.2,route\n")
            values=dict(baseline_inventory=a,baseline_relations=p,current_inventory=b,current_relations=q)
            result=compare_topologies(values)
            self.assertEqual(result.metrics,{"Before links":3,"After links":3,"Added":2,"Removed":2,"Unchanged":1})
            rows={(r["source"],r["target"],r["relationship"]):r for r in result.rows}
            same=rows[("192.0.2.1","2001:db8::1","link")]
            self.assertEqual((same["change"],same["before_source_name"],same["after_source_name"]),("Unchanged","Old gateway","New gateway"))
            self.assertEqual(rows[("192.0.2.2","2001:db8::1","route")]["change"],"Removed")
            self.assertEqual(rows[("2001:db8::1","192.0.2.2","route")]["change"],"Added")
            self.assertEqual(len(result.edges),4)
            lines=q.read_text().splitlines();q.write_text("\n".join([lines[0],*reversed(lines[1:])])+"\n")
            self.assertEqual(compare_topologies(values).rows,result.rows)
    def test_empty_and_invalid_endpoint(self):
        from studio_core import compare_topologies
        with tempfile.TemporaryDirectory() as d:
            root=Path(d); a,b,p,q=[root/name for name in ("before.csv","after.csv","links-before.csv","links-after.csv")]
            for f in (a,b):f.write_text("address,name\n192.0.2.1,A\n")
            for f in (p,q):f.write_text("source,target,relationship\n")
            values=dict(baseline_inventory=a,baseline_relations=p,current_inventory=b,current_relations=q)
            result=compare_topologies(values)
            self.assertEqual(result.rows,[])
            self.assertEqual(result.metrics["Added"],0)
            q.write_text("source,target,relationship\n192.0.2.1,192.0.2.9,unknown\n")
            with self.assertRaises(ValueError):compare_topologies(values)
            q.write_text("source,target,relationship\n");p.write_text("source,target,relationship\n192.0.2.1,192.0.2.9,unknown\n")
            with self.assertRaises(ValueError):compare_topologies(values)
