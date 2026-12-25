"""Synthetic dense-model records, no model files or inference required."""
import copy
import unittest

from replication_audit import dense_audit as d


def fake_pairs():
    result = {}
    for q in d.ba.questions():
        a,b = (sum(q[k][:2]) for k in "ab")
        result[q["id"]] = [(a,b+1,a+b+1),(a+1,b,a+b+1)]
    return result


def make_study():
    pairs = fake_pairs()
    grid = d.jobs(pairs)
    spec = d.locked()
    data = dict(version=spec,grid=d.sha(grid),plans=d.frames(),batches=[],
                calibration=[[i,k,.001,31,31,1,1] for i in range(4) for k in range(2)])
    for job in grid:
        mode = job["mode"]
        template = mode in ("eq","fields")
        if template:
            fid,cell,_ = job["id"].split("/")
            a,b = d.sa.variants(d.sa.design()[0][int(fid)][1])[cell]
            t = a+b if mode=="eq" else a
            digits = "000000" if cell in ("A","B") else f"{a}{b}{t}"
            e = [b,a+b] if mode=="fields" and cell not in ("A","B") else []
        else:
            pair = pairs[job["id"].split("/")[0]]
            a,b = pair[0][0],pair[1][1]
            digits = f"{a}{b}{a+b}" if mode in ("row.short.fwd","row.short.rev") else "000000"
            e = []
        record = dict(id=job["id"],digits=digits,ended=template,expression=e,
                      count=8 if e else int(template))
        block = dict(prefill=64,out=17 if template else 31,records=[record],seconds=.001,with_tail=.002)
        data["batches"].append(dict(batch=block,sha=d.sha(block),version=spec))
    return pairs,data


class TestDense(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.pairs,cls.data = make_study()

    def test_complete(self):
        z = d.audit(self.data,self.pairs)
        self.assertEqual(z["contrasts"]["strict"]["wins"],48)
        self.assertEqual(z["contrasts"]["continued"]["both"],48)
        self.assertEqual(z["contrasts"]["complete"]["both"],48)
        self.assertEqual(z["totals"]["fields"]["extended"],384)
        self.assertEqual(z["readouts"]["opportunity"],96)
        self.assertEqual(z["strict"]["wins"],96)
        self.assertEqual(z["cost"]["short"]["calls"],384)
        self.assertEqual(z["cost"]["eq"]["calls"],528)

    def test_incomplete_or_corrupt(self):
        for key,bad in (("grid","bad"),("version","bad"),("batches",self.data["batches"][:-1]),
                        ("calibration",[[0,0,.001,31,31,1,1]]*8)):
            with self.assertRaises(ValueError):
                d.audit(dict(self.data,**{key:bad}),self.pairs)
        plans = copy.deepcopy(self.data["plans"])
        plans["row.given.fwd"][2] = plans["row.short.fwd"][2]
        with self.assertRaises(ValueError):
            d.audit(dict(self.data,plans=plans),self.pairs)
        for key,bad in (("digits","123٤56"),("ended",False),("expression",[10,1000]),("count",0)):
            data = dict(self.data,batches=self.data["batches"].copy())
            entry = copy.deepcopy(data["batches"][0])
            entry["batch"]["records"][0][key] = bad
            entry["sha"] = d.sha(entry["batch"])
            data["batches"][0] = entry
            with self.assertRaises(ValueError):
                d.audit(data,self.pairs)

    def test_masking_and_role(self):
        out = {k:(0,0,0) for k in d.READS}
        p = [(23,28,51),(28,22,50)]
        out["row.short.fwd"] = out["row.short.rev"] = (23,22,45)
        self.assertTrue(d.readout((23,22),p,out)["short_strict"])
        out["row.short.mask1"] = (15,30,45)
        self.assertFalse(d.readout((23,22),p,out)["short_strict"])
        out["row.short.fwd"] = (22,23,45)
        self.assertFalse(d.readout((23,22),p,out)["short_exact"])
        p[0] = (23,45,68)
        self.assertFalse(d.readout((23,22),p,out)["opportunity"])
