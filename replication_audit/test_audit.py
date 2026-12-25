"""Small adversarial fixture tests, no model imports."""
import unittest
from replication_audit import audit


class CheckAudit(unittest.TestCase):
    def test_exact(self):
        self.assertEqual(audit.exact(8,0), 0.0078125)
        self.assertEqual(audit.exact(0,0), 1.0)
        self.assertAlmostEqual(audit.exact(6,10), 0.454498291015625)
    def test_width(self):
        self.assertEqual(audit.read_numbers('50 70 14 02 40 50 0', (2,2,3,3,3)), (50,70,140,240,500))
        for text in ['50 70 14', 'a 50 70 14 02 40 50 0', '50 70 14 02 40 50 00']:
            with self.assertRaises(ValueError):
                audit.read_numbers(text, (2,2,3,3,3))
    def test_order_and_tamper(self):
        v=audit.load('format')
        out=audit.audit_format(v)
        self.assertEqual(out['same_order'],[48,48,3])
        v['records'][0]['equation']['00']['out']+=1
        with self.assertRaises(ValueError):
            audit.audit_format(v)
    def test_bad_bridge(self):
        d=audit.load('bridge')
        del d['records']['965']['equation']['dropA']
        with self.assertRaises(ValueError):
            audit.audit_bridge(d)
    def test_duplicate_question(self):
        d=audit.load('crossed')
        d['records'][-1]=d['records'][0]
        with self.assertRaises(ValueError):
            audit.audit_routing(d)
    def test_overlap(self):
        out=audit.audit_overlap(audit.load('crossed'),audit.load('format'))
        self.assertEqual(out['ordered_repeats'],[])
        self.assertEqual(out['unordered_repeats'],[[54,24],[32,46],[49,31]])
        self.assertEqual(out['sensitivity_strict_p'],0.0625)

    def test_paired_rescues(self):
        out=audit.audit_routing(audit.load('crossed'))
        self.assertEqual(out['source_vs_fresh']['target'], {'wins':4,'losses':0,'p':0.125})
        self.assertEqual(out['different_source_hits'],0)
        self.assertEqual(out['arms']['target']['rescued_www'],0)
