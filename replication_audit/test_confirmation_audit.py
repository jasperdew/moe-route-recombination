"""Saved-data and synthetic checks without importing the experiment."""
import unittest
from unittest.mock import patch

from replication_audit import confirmation_audit as ca


class TestConfirmation(unittest.TestCase):
    def setUp(self):
        self.q = dict(id="confirm-00",a=[11,12],b=[17,21],reverse=False)
        self.pair = [(23,48,71),(39,38,77)]
        self.gold = (23,38,61)
        self.out = {mode:(0,0,0) for mode in ca.READS}
        self.out.update({"field.short.fwd":self.gold,"field.short.rev":self.gold,
                         "field.short.editA":(24,38,62),"field.short.editB":(23,39,62),
                         "field.short.foilA":self.gold,"field.short.foilB":self.gold})

    def test_grid(self):
        qs = ca.questions()
        self.assertEqual(len(qs),96)
        self.assertEqual(len(ca.READS),12)
        forbidden = ca.previous()
        for q in qs:
            a,b = (sum(q[k][:2]) for k in "ab")
            key = tuple(sorted((a,b)))
            self.assertNotIn(key,forbidden)
            forbidden.add(key)
            self.assertLessEqual(a+b+1,99)
            for k in "ab":
                x,y,u,v,w,r,t = q[k]
                self.assertEqual(x+y,u+v-w+r-t)

    def test_mask_and_edit(self):
        q,p = self.q,self.pair
        ff = ca.prompt(q,p,"field.short.fwd")
        for kind,before,after in [("editA","23","24"),("editB","38","39"),
                                  ("foilA","39","40"),("foilB","48","49")]:
            self.assertEqual(ca.prompt(q,p,"field.short."+kind),ff.replace(before,after))
        self.assertEqual(ca.prompt(q,p,"field.short.mask0"),ff.replace("23","x_x").replace("48","x_x"))
        self.assertEqual(ca.prompt(q,p,"field.short.rev"),ca.prompt(dict(q,reverse=True),p,"field.short.fwd"))
        self.assertIn("A (long) = 98",ca.prompt(q,[p[0],(99,38,13)],"field.short.foilA"))

    def test_success_and_failure(self):
        z = ca.metrics(self.q,self.pair,self.out)
        self.assertTrue(z["field_strict"])
        self.assertFalse(z["row_strict"])
        self.assertTrue(z["opportunity"])
        self.out["field.short.mask1"] = (31,30,61)
        self.assertFalse(ca.metrics(self.q,self.pair,self.out)["field_strict"])
        self.out["field.short.rev"] = (38,23,61)
        self.assertFalse(ca.metrics(self.q,self.pair,self.out)["field_both"])
        del self.out["field.short.mask0"]
        with self.assertRaises(ValueError):
            ca.metrics(self.q,self.pair,self.out)

    def test_historical_strict(self):
        review = ca.historical()
        self.assertEqual(sorted(review["strict"]),["bind-15","bind-62","bind-91","bind-95"])
        self.assertEqual(review["overflow"],41)
        self.assertEqual(review["prefix"],41)
        self.assertEqual(review["consistent_pairs"],60)
        self.assertEqual(review["consistent_field_both"],12)
        self.assertEqual(review["consistent_row_strict"],3)
        self.assertEqual(review["both_orders_if_consistent"]["wins"],10)
        self.assertEqual(review["both_orders_if_consistent"]["losses"],1)
        self.assertEqual(review["both_orders_if_consistent"]["n"],60)

    def test_false_prefix(self):
        for first in ((23,81,10),(23,48,70)):
            z = ca.metrics(self.q,[first,self.pair[1]],self.out)
            self.assertTrue(z["field_strict"])
            self.assertFalse(z["field_clean_strict"])
            self.assertFalse(z["selective"])
            self.assertEqual(z["fits"],first[1]==48)
        self.assertTrue(ca.metrics(self.q,self.pair,self.out)["selective"])
        self.out["field.short.foilA"] = (24,38,62)
        self.assertFalse(ca.metrics(self.q,self.pair,self.out)["selective"])

    def test_complete_grid(self):
        from replication_audit.test_divergence_audit import replay, trace
        data = dict(entries=[],version="fixture",replay=replay())
        for q in ca.questions():
            a,b = (sum(q[k][:2]) for k in "ab")
            pair = [(a,b+1,a+b+1),(a+1,b,a+b+1)]
            for arm in ca.ARMS:
                for job in [0,1,*ca.READS]:
                    i = job if type(job) is int else None
                    if i is not None:
                        source, result = ca.ba.candidate(q,i),pair[i]
                    else:
                        source = ca.prompt(q,pair,job)
                        if job.startswith("field.") and "mask" not in job:
                            x,y = a+int(job.endswith("editA")),b+int(job.endswith("editB"))
                            result = x,y,x+y
                        else:
                            result = 0,0,0
                    active = i is not None and arm=="target"
                    row = dict(text=" ".join(f"{n:02d}" for n in result),prompt=ca.sha(source.encode()),
                               seed=ca.ba.seed("sample",q["id"],i),inp=63 if i is not None else 78,
                               out=56 if i is not None else 31,stim=["BA"[i]] if active else [],seconds=.1,
                               route=ca.ba.seed("dispatch",q["id"],i) if active else None,
                               changed=48 if active else 0,trace=trace() if active else [])
                    data["entries"].append(dict(version="fixture",q=q["id"],name=f"{arm}-{job}",
                                                row=row,sha=ca.sha(row)))
        with patch.object(ca,"locked",return_value="fixture"):
            result = ca.audit(data)
            self.assertEqual(result["contrasts"]["target"]["wins"],96)
            self.assertEqual(result["contrasts"]["target"]["p"],2**-95)
            self.assertEqual(result["totals"]["ordinary"]["selective"],96)
            self.assertEqual(result["cost"]["target"]["candidates"]["interventions"],9216)
            self.assertEqual(result["routing"]["field_clean_strict"]["both"],96)
            self.assertEqual(result["fits"]["target"]["n"],96)
            bad = data["entries"][11]
            bad["row"]["prompt"] = "bogus"
            bad["sha"] = ca.sha(bad["row"])
            with self.assertRaises(ValueError):
                ca.audit(data)
            data["entries"][11] = data["entries"][1]
            with self.assertRaises(ValueError):
                ca.audit(data)
