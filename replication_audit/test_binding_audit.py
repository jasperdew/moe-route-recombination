"""Small counterexamples for the offline answer-label audit."""
import unittest

from replication_audit import binding_audit as ba


class TestBinding(unittest.TestCase):
    def setUp(self):
        self.q = dict(id="bind-00",a=[11,12,15,19,12,22,21],
                      b=[17,21,31,20,16,19,16],reverse=False)
        self.pair = [(23,48,71),(39,38,77)]
        self.gold = (23,38,61)
        self.out = {mode:(0,0,0) for mode in ba.READS}
        self.out.update({"row.short.fwd":self.gold,"row.short.rev":self.gold,
                         "row.flipA.fwd":self.pair[1],"row.flipB.fwd":self.pair[0],
                         "group.given.rev":self.gold,"group.given.fwd":self.gold})

    def test_grid(self):
        questions = ba.questions()
        self.assertEqual(len(questions),96)
        self.assertEqual(sum(q["reverse"] for q in questions),48)
        self.assertEqual(len(ba.READS),18)
        old = ba.old_pairs()
        self.assertEqual(len(old),80)
        for q in questions:
            pair = tuple(sorted(sum(q[k][:2]) for k in ("a","b")))
            self.assertNotIn(pair,old)
            old.add(pair)
            for k in "ab":
                x,y,u,v,w,r,t = q[k]
                self.assertEqual(x+y,u+v-w+r-t)

    def test_modes(self):
        q,p = self.q,self.pair
        self.assertEqual(ba.candidate(q,0),"Calculate A, B and their sum.\nA = 11 + 12\nB = 31 + 20 - 16 + 19 - 16")
        for lab in ["given","plain","flipA","flipB"]:
            self.assertEqual(ba.prompt(q,p,f"row.{lab}.fwd"),ba.prompt(q,p,"row.short.fwd"))
        self.assertTrue(ba.prompt(q,p,"row.short.mask1").endswith("A (long) = x_x, B (short) = x_x"))
        self.assertEqual(ba.prompt(q,p,"group.given.fwd").splitlines()[1],"A (short) = 23, B (short) = 38")
        self.assertEqual(ba.prompt(q,p,"field.short.rev").splitlines()[1],"A (long) = 39, A (short) = 23")
        self.assertEqual(ba.prompt(dict(q,reverse=True),p,"group.given.rev"),ba.prompt(q,p,"group.given.fwd"))

    def test_recovery(self):
        stats = ba.metrics(self.q,self.pair,self.out)
        for key in ("opportunity","short_strict","short_both","switch_both","group_given_both"):
            self.assertTrue(stats[key],key)
        self.assertFalse(stats["given_strict"])
        self.out["row.short.mask1"] = (31,30,61)
        self.assertFalse(ba.metrics(self.q,self.pair,self.out)["short_strict"])
        self.out["row.short.rev"] = (38,23,61)
        self.assertFalse(ba.metrics(self.q,self.pair,self.out)["short_both"])
        del self.out["row.plain.fwd"]
        with self.assertRaises(ValueError):
            ba.metrics(self.q,self.pair,self.out)

    def test_eligibility(self):
        for bad in ((23,61,84),(23,38,99),(23,43,61),(19,43,62)):
            z = ba.metrics(self.q,[bad,self.pair[1]],self.out)
            self.assertFalse(z["opportunity"])
            self.assertFalse(z["short_strict"])

    def test_selective_and_layout(self):
        z = ba.metrics(self.q,self.pair,self.out)
        self.assertTrue(z["selective"])
        self.assertTrue(z["group_given_both_exact"])
        self.assertFalse(z["group_given_copied_row"])
        self.assertTrue(z["group_displayed_first"])
        same = ba.metrics(self.q,[self.gold,self.gold],{k:self.gold for k in ba.READS})
        self.assertTrue(same["switch"])
        self.assertFalse(same["switch_both"])
        self.assertFalse(same["selective"])
        self.assertTrue(same["short_both_exact"])
        self.assertFalse(same["short_both"])

    def test_synthetic_study(self):
        from unittest.mock import patch
        from replication_audit.test_divergence_audit import replay, trace
        data = dict(entries=[],version="fixture",replay=replay())
        for q in ba.questions():
            a,b = (sum(q[k][:2]) for k in "ab")
            pair = [(a,b+1,a+b+1),(a+1,b,a+b+1)]
            for arm in ba.ARMS:
                for job in [0,1,*ba.READS]:
                    i = job if type(job) is int else None
                    if i is not None:
                        source, result = ba.candidate(q,i),pair[i]
                    else:
                        source = ba.prompt(q,pair,job)
                        result = {"row.short.fwd":(a,b,a+b),"row.short.rev":(a,b,a+b),
                                  "row.flipA.fwd":pair[1],"row.flipB.fwd":pair[0]}.get(job,(0,0,0))
                    stim = [] if i is None or arm=="ordinary" else ["cue" if arm=="sham" else "BA"[i]]
                    row = dict(text=" ".join(f"{n:02d}" for n in result),prompt=ba.sha(source.encode()),
                               seed=ba.seed("sample",q["id"],i),inp=63 if i is not None else 78,
                               out=56 if i is not None else 31,stim=stim,seconds=.1,
                               route=ba.seed("dispatch",q["id"],i) if stim else None,
                               changed=48 if stim else 0,trace=trace() if stim else [])
                    data["entries"].append(dict(version="fixture",q=q["id"],name=f"{arm}-{job}",
                                                row=row,sha=ba.sha(row)))
        with patch.object(ba,"locked",return_value="fixture"):
            result = ba.audit(data)
            self.assertEqual(result["contrasts"]["target"]["wins"],96)
            self.assertEqual(result["contrasts"]["target"]["p"],2**-95)
            self.assertEqual(result["totals"]["ordinary"]["selective"],96)
            self.assertEqual(result["cost"]["target"]["candidates"]["interventions"],9216)
            self.assertEqual(result["routing"]["short_strict"]["ordinary"]["both"],96)
            budget = result["charged"]["target"]
            self.assertEqual(budget["given_strict"]["inp"],96*438)
            self.assertEqual(budget["short_strict"]["out"],96*236)
            self.assertEqual(budget["short_fwd"]["calls"],96*3)
            self.assertEqual(budget["given_fwd"]["out"],96*143)
            self.assertEqual(budget["physical"]["calls"],96*20)
            bad = data["entries"][2]
            bad["row"]["prompt"] = "bogus"
            bad["sha"] = ba.sha(bad["row"])
            with self.assertRaises(ValueError):
                ba.audit(data)
            data["entries"][2] = data["entries"][1]
            with self.assertRaises(ValueError):
                ba.audit(data)
