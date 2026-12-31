from pathlib import Path
import tempfile
import unittest
from studio_core import inventory,topology,compare

class NetworkStudioTests(unittest.TestCase):
    def test_scope_and_graph_and_drift(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"assets.csv";q=Path(d)/"relations.csv";n=Path(d)/"after.csv"
            p.write_text("address,name,role\n192.0.2.1,Gateway,router\n2001:db8::1,Server,service\n")
            q.write_text("source,target,relationship\n192.0.2.1,2001:db8::1,declared link\n")
            r=inventory(dict(file=p,scope="192.0.2.0/24"));self.assertEqual(r.metrics['Outside scope'],1);self.assertEqual(r.metrics['Segments'],2)
            self.assertEqual(topology(dict(inventory=p,relations=q)).edges,[('192.0.2.1','2001:db8::1','declared link')])
            n.write_text("address,name,role\n192.0.2.1,Gateway,firewall\n192.0.2.2,Host,service\n")
            c=compare(dict(baseline=p,current=n));self.assertEqual({r['change'] for r in c.rows},{"Changed","Removed","Added"})
    def test_duplicate_and_unknown_relationship(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"assets.csv";q=Path(d)/"relations.csv"
            p.write_text("address,name\n192.0.2.1,A\n192.0.2.1,B\n")
            with self.assertRaises(ValueError): inventory(dict(file=p,scope=""))
            p.write_text("address,name\n192.0.2.1,A\n");q.write_text("source,target,relationship\n192.0.2.1,192.0.2.2,unknown\n")
            with self.assertRaises(ValueError): topology(dict(inventory=p,relations=q))
