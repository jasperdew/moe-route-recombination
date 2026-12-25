"""Falsification fixtures for the independent two-view audit. No inference."""
import copy
import unittest

from replication_audit import divergence_audit as d


def trace():
    return [[list(range(8)),[0,1,2,3,4,8,7,9]] for _ in range(48)]


def replay():
    return [dict(i=i,arm=arm,changed=48,max_deltas=[0]*4+[1]*4,trace=trace(),
                 weights=[[.125]*8 for _ in range(48)])
            for i in [0,1] for arm in ("target","sham")]


class TestDivergence(unittest.TestCase):
    def setUp(self):
        self.ab = (23,38)
        self.pair = [(23,43,66),(26,38,64)]
        self.gold = (23,38,61)
        self.answers = {m:self.gold if m in ("full","reverse","blind","blind_reverse")
                        else (11,11,22) for m in d.MODES}

    def test_grid(self):
        self.assertEqual(len(d.questions()),64)
        self.assertEqual(d.sha(d.questions()),"2312c4884531a9fe832c68e49b6e8a496cd52d066f1d086ec93284abe520040a")
        self.assertEqual(len(d.locked()),64)

    def test_controls(self):
        z = d.score(self.ab,self.pair,self.answers)
        for k in ("opportunity","strict","recovered","blind_strict","short_rule_recovered","min_rule"):
            self.assertTrue(z[k],k)
        self.assertFalse(z["novel_selection"])
        self.answers["mask0"] = (31,30,61)
        self.answers["blind_mask1"] = (31,30,61)
        z = d.score(self.ab,self.pair,self.answers)
        self.assertFalse(z["strict"])
        self.assertFalse(z["blind_strict"])
        self.assertTrue(z["recovered"])
        self.answers["full"] = (31,30,61)
        z = d.score(self.ab,self.pair,self.answers)
        self.assertTrue(z["cancellation"])
        self.assertFalse(z["recovered"])
        del self.answers["reverse"]
        with self.assertRaises(ValueError):
            d.score(self.ab,self.pair,self.answers)

    def test_exclusions(self):
        for bad in [(23,61,84),(23,38,88),(23,43,61),(19,43,62)]:
            z = d.score(self.ab,[bad,self.pair[1]],self.answers)
            self.assertFalse(z["opportunity"])
        z = d.score(self.ab,self.pair[::-1],self.answers)
        self.assertTrue(z["novel_selection"])
        self.assertFalse(z["short_rule_exact"])

    def test_prompt_identity(self):
        q = dict(a=[10,13,11],b=[19,19,16],reverse=True)
        self.assertEqual(d.problem(q,0),"Calculate A, B and their sum.\nA = 10 + 13\nB = 35 + 19 - 16")
        self.assertEqual(d.evidence(q,self.pair,"blind_mask0"),
                         "Two estimates per value. Use the given estimates below. Give A, B and their sum.\n"
                         "A (given) = 26, B (given) = 38\nA (given) = x_x, B (given) = x_x")
        self.assertTrue(d.evidence(q,self.pair,"reverse").endswith("A (long) = 26, B (short) = 38"))
        self.assertTrue(d.evidence(q,self.pair,"swap").endswith("A (long) = 23, B (short) = 43"))
        self.assertEqual(d.evidence(q,self.pair,"none").count("x_x"),4)

    def test_dispatch(self):
        d.check_replay(replay())
        for field,value in (("i",1),("weights",[[.3]*8]*48),("changed",47),
                            ("max_deltas",[1]*8),("trace",[])):
            bad = replay()
            bad[0][field] = value
            with self.assertRaises(ValueError):
                d.check_replay(bad)
        for ids in ([1,0,2,3,4,8,7,9],[0,1,2,3,4,5,6,6],[0,1,2,3,4,5,6,32]):
            broken = trace()
            broken[3][1] = ids
            with self.assertRaises(ValueError):
                d.dispatch(broken)
        z = trace()
        z[0][1] = [0,1,2,3,4,7,6,5]
        self.assertEqual(d.dispatch(z),47)

    def test_entry_checks(self):
        q = d.questions()[0]
        prompt = d.problem(q,0)
        row = dict(text="20 38 58",prompt=d.sha(prompt.encode()),inp=55,out=48,seconds=0.1,
                   seed=d.seed("sample",q["id"],0),route=d.seed("dispatch",q["id"],0),
                   stim=["B"],changed=48,trace=trace())
        item = dict(version="abc",q=q["id"],name="target-0",row=row,sha=d.sha(row))
        self.assertEqual(d.check_item(item,"abc",q,"target",0,prompt),(20,38,58))
        for field,value in (("prompt","bogus"),("stim",["A"]),("route",None),("changed",47),
                            ("inp",54),("out",47),("seconds",0),("text","20 38 ٥٨")):
            malformed = copy.deepcopy(item)
            malformed["row"][field] = value
            malformed["sha"] = d.sha(malformed["row"])
            with self.assertRaises(ValueError):
                d.check_item(malformed,"abc",q,"target",0,prompt)

    def test_end_to_end_and_tamper(self):
        version = d.locked()
        entries = []
        for q in d.questions():
            a,b = (sum(q[k][:2]) for k in ("a","b"))
            pair = [(a,b+5,a+b+5),(a+3,b,a+b+3)]
            for arm in (*d.ARMS,"planted"):
                for job in ([0,1] if arm!="planted" else [])+list(d.MODES):
                    i = job if type(job) is int else None
                    if i is not None:
                        prompt, result = d.problem(q,i), pair[i]
                    else:
                        prompt = d.evidence(q,pair,job)
                        result = (a,b,a+b) if job in ("full","blind","reverse","blind_reverse") else (0,0,0)
                    stim = [] if i is None or arm=="ordinary" else ["cue" if arm=="sham" else "BA"[i]]
                    row = dict(text=" ".join(f"{x:02d}" for x in result),prompt=d.sha(prompt.encode()),
                               inp=55 if i is not None else 78,out=48 if i is not None else 28,seconds=.1,
                               seed=d.seed("sample",q["id"],i),route=d.seed("dispatch",q["id"],i) if stim else None,
                               stim=stim,changed=48 if stim else 0,trace=trace() if stim else [])
                    entries.append(dict(q=q["id"],name=f"{arm}-{job}",version=version,row=row,sha=d.sha(row)))
        data = dict(entries=entries,version=version,replay=replay())
        z = d.audit(data)
        self.assertEqual(z["stats"]["target"]["strict"],64)
        self.assertEqual(z["stats"]["ordinary"]["blind_strict"],64)
        self.assertEqual(z["cost"]["ordinary"]["calls"],192)
        self.assertEqual(z["cost"]["ordinary"]["inp"],12032)
        self.assertEqual(z["cost"]["ordinary"]["out"],7936)
        self.assertEqual(z["cost"]["target"]["changed"],6144)
        self.assertEqual(z["cost"]["diagnostics"]["calls"],1728)
        self.assertEqual(z["contrasts"]["strict"]["ordinary"]["p"],1.0)
        self.assertEqual(z["contrasts"]["recovered"]["ordinary"]["both"],64)
        bad = entries[-1]
        bad["row"]["prompt"] = entries[0]["row"]["prompt"]
        bad["sha"] = d.sha(bad["row"])
        with self.assertRaises(ValueError):
            d.audit(data)
        entries[-1] = entries[0]
        with self.assertRaises(ValueError):
            d.audit(data)
