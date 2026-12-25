"""No inference. Use fake label responses and the historical numeric releases."""
import copy
import unittest

from replication_audit import transfer_audit as ta


def synth():
    pairs = {}
    for q in ta.ca.questions():
        a,b = (sum(q[k][:2]) for k in "ab")
        pairs[q["id"]] = [(a,b+1,a+b+1),(a+1,b,a+b+1)]
    grid = ta.jobs(pairs)
    spec = ta.locked()
    data = dict(version=spec,grid=ta.sha(grid),plan=ta.da.frames()["row.short.fwd"],batches=[],
                calibration=[[i,k,.001,31,31,1,1] for i in range(4) for k in range(2)])
    for job in grid:
        pair = pairs[job["id"].split("/")[0]]
        mode = job["mode"]
        if mode.startswith("field.") and "mask" not in mode:
            a = pair[0][0]+int(mode.endswith("editA"))
            b = pair[1][1]+int(mode.endswith("editB"))
            digits = f"{a}{b}{a+b}"
        else:
            digits = "000000"
        r = dict(id=job["id"],digits=digits,ended=False,expression=[],count=0)
        block = dict(prefill=75,out=31,records=[r],seconds=.001,with_tail=.002)
        data["batches"].append(dict(batch=block,sha=ta.sha(block),version=spec))
    return data,pairs


class TestTransfer(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data,cls.pairs = synth()

    def test_primary(self):
        z = ta.audit(self.data,self.pairs)
        self.assertEqual(z["cost"]["row"]["calls"],384)
        self.assertEqual(z["cost"]["field"]["inp"],384*75)
        self.assertEqual(z["cost"]["edits"]["calls"],384)
        self.assertEqual(z["contrasts"]["clean_strict"]["wins"],96)
        self.assertEqual(z["contrasts"]["strict"]["p"],2**-95)
        self.assertEqual(z["totals"]["selective"],96)

    def test_bad_release(self):
        for k,bad in (("grid","bad"),("version","bad"),("plan",self.data["plan"][::-1]),
                      ("batches",self.data["batches"][:-1]),("calibration",[[0,0,.001,31,31,1,1]]*8)):
            with self.assertRaises(ValueError):
                ta.audit(dict(self.data,**{k:bad}),self.pairs)
        changed = copy.deepcopy(self.pairs)
        changed["confirm-00"][0] = (20,21,41)
        with self.assertRaises(ValueError):
            ta.audit(self.data,changed)
        for k,v in (("count",1),("digits","１２３４５６"),("ended",True)):
            packets = list(self.data["batches"])
            entry = copy.deepcopy(packets[0])
            entry["batch"]["records"][0][k] = v
            entry["sha"] = ta.sha(entry["batch"])
            packets[0] = entry
            with self.assertRaises(ValueError):
                ta.audit(dict(self.data,batches=packets),self.pairs)

    def test_numeric_comparison(self):
        r = dict(digits="145314",expression=[53,67],ended=True)
        z = ta.presentation(r,(14,53))
        self.assertTrue(z["operand_match"])
        self.assertTrue(z["explicit_verified"])
        self.assertTrue(z["continuation_rescue"])
        r.update(digits="145313",expression=[54,67])
        z = ta.presentation(r,(14,53))
        self.assertTrue(z["completed_total"])
        self.assertFalse(z["explicit_verified"])
        self.assertFalse(z["verified_total"])
        r.update(digits="531467",expression=[])
        self.assertTrue(ta.presentation(r,(14,53))["verified_total"])
        r["ended"] = False
        self.assertFalse(ta.presentation(r,(14,53))["completed_total"])

    def test_historical_overlap(self):
        out = ta.shared()
        self.assertEqual(out["families"],48)
        self.assertEqual(out["presentations"],384)
        self.assertEqual(out["qwen"]["fields"]["completed_total"],381)
        self.assertEqual(out["qwen"]["eq"]["operand_match"],171)
        self.assertEqual(out["qwen"]["paired"]["continued"]["b"],43)
        self.assertEqual(out["all_four"]["parsed_and_both_operands"]["n"],171)
        self.assertEqual(out["all_four"]["parsed_and_ordered"]["n"]<=163,True)
        for name in ("granite","qwen"):
            for mode in ("eq","fields"):
                parts = out[name]["diagnostics"][mode]
                self.assertEqual(sum(parts.values()),48)
