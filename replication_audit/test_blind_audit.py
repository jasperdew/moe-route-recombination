"""Offline adversarial fixtures for the three-domain source study."""
import unittest
from collections import Counter

from replication_audit import blind_audit as ba


class TestBlindAudit(unittest.TestCase):
    def test_require_unique_solution(self):
        self.assertEqual(ba.unique([(2,3)]),(2,3))
        for bad in ([],[(2,3),(3,2)]):
            with self.assertRaises(ValueError):
                ba.unique(bad)

    def test_design(self):
        qs = ba.questions()
        self.assertEqual(len(qs),384)
        self.assertEqual(sorted(Counter(ba.domain(q) for q in qs).values()),[128]*3)
        self.assertEqual(len({q["id"] for q in qs}),384)
        for q in qs:
            self.assertEqual(ba.solve(q),ba.expected(q))

    def test_parse_every_view(self):
        for q in ba.questions():
            for view in range(3):
                self.assertEqual(ba.read_problem(ba.problem(q,view)),ba.solve(q))
            for j in range(2):
                new = ba.edit(q,j)
                self.assertEqual(ba.read_problem(ba.problem(new)),ba.solve(new))
                self.assertNotEqual(ba.solve(new)[j],ba.solve(q)[j])
                self.assertEqual(ba.solve(new)[1-j],ba.solve(q)[1-j])

    def test_ambiguity_failure(self):
        q = dict(kind="logic",data=[[[1,2,3,4],[1,2,8,9]],[[1,3,5,7],[1,2,4,6]]])
        with self.assertRaises(ValueError):
            ba.read_problem(ba.problem(q))
        q["data"][0][1] = [5,6,7,8]
        with self.assertRaises(ValueError):
            ba.solve(q)
        q = dict(kind="plan",data=[[[4,8,2,6,5],4],[[7,3,1,6,2],2]])
        self.assertEqual(ba.read_problem(ba.problem(q)),"53")
        q["data"][0][1] = 8
        with self.assertRaises(ValueError):
            ba.solve(q)
        q = dict(kind="docs",data=[[list("KMLN"),[7,4,9,3]],[list("KLMN"),[8,1,9,5]]])
        self.assertEqual(ba.read_problem(ba.problem(q)),"78")

    def test_no_hidden_labels(self):
        q = dict(ba.questions()[0],order=[2,0,1])
        pool = ["12","34","56"]
        self.assertEqual(ba.synthesis(q,pool),ba.synthesis(dict(q,gold="44"),pool))
        self.assertIn("A: 5, 1, 3",ba.synthesis(q,pool))
        self.assertIn("B: 6, 0, 4",ba.synthesis(q,pool,"mask0"))
        self.assertIn("B: 5, 1, 3",ba.synthesis(q,pool,"swap"))
        self.assertIn("A: 3, 1, 5",ba.synthesis(q,pool,"reverse"))
        self.assertEqual(ba.synthesis(q,pool,"fresh").count("0"),7)

    def test_strong_specificity(self):
        q = ba.questions()[0]
        g = ba.solve(q)
        x,y = ("1" if c!="1" else "2" for c in g)
        d = {k:x+y for k in ba.CANDIDATES+ba.READERS+ba.EXTRA}
        d.update(o0=g[0]+y,r1=x+g[1],R=g,V=g,M2=g,
                 C0=ba.solve(ba.edit(q,0)),C1=ba.solve(ba.edit(q,1)))
        z = ba.measure(q,d)
        self.assertTrue(z["R_opportunity"] and z["strong"] and z["specific"])
        d["M2"] = x+y
        self.assertTrue(ba.measure(q,d)["strong"])
        self.assertFalse(ba.measure(q,d)["specific"])
        d["M1"] = g
        self.assertFalse(ba.measure(q,d)["dependent"])
        del d["M0"]
        with self.assertRaises(ValueError):
            ba.measure(q,d)

    def test_exclusion_and_order(self):
        self.assertFalse(ba.opportunity("12",["12","13","44"]))
        self.assertFalse(ba.opportunity("12",["21","23","34"]))
        self.assertTrue(ba.opportunity("12",["14","32","21"]))
        self.assertEqual(ba.vote(["16","34","52"]),"16")
        self.assertEqual(ba.vote(["22","34","14","32"]),"32")
        q = ba.questions()[1]
        g = ba.solve(q)
        d = {k:g for k in ba.CANDIDATES+ba.READERS}
        z = ba.measure(q,d)
        self.assertFalse(z["recovered"])
        self.assertFalse(z["reverse_changed"])
        d["M0"] = g
        with self.assertRaises(ValueError):
            ba.measure(q,d)

    def test_granite_rows(self):
        from replication_audit.test_divergence_audit import trace
        q = next(q for q in ba.questions() if q["kind"]=="logic")
        g = ba.expected(q)
        d = {k:g for k in ba.CANDIDATES+ba.READERS}
        row = dict(id=q["id"],calls={})
        for k in d:
            active = k in ("r1","r2","s1","s2")
            i = int(k[1]) if k in ba.CANDIDATES else 3
            row["calls"][k] = dict(pred=d[k],raw=96 if i<3 or k=="U" else 133,
                                  inp=96 if i<3 else 133,out=12,seconds=.1,
                                  prompt=ba.sha(ba.render(q,k,ba.pools(d)).encode()),
                                  seed=ba.seed("sample",q["id"],i),prob=[.8,.9],
                                  route=ba.seed("dispatch",q["id"],i) if active else None,
                                  changed=48 if active else 0,trace=trace() if active else [])
        scores,cost = ba.granite_rows([q],[row])
        self.assertEqual(cost["r1"]["changed"],48)
        self.assertTrue(scores[0]["R"])
        for k,key,value in (("R","prompt","bad"),("F","inp",132),("r2","route",None),
                            ("s1","trace",[]),("U","out",13),("P","pred","00"),("o0","prob",[-1,1])):
            broken = dict(row,calls=dict(row["calls"]))
            broken["calls"][k] = dict(row["calls"][k],**{key:value})
            with self.assertRaises(ValueError):
                ba.granite_rows([q],[broken])

    def test_granite_replay(self):
        from replication_audit.test_divergence_audit import trace
        rows = [dict(id="fixture-"+kind+"-000",k=k,trace=trace(),deltas=[0,0,.1,.2],weights=[[.125]*8]*48)
                for kind in ba.HEADS for k in ("r1","s1")]
        ba.replay(rows)
        rows[0]["deltas"][0] = .15
        with self.assertRaises(ValueError):
            ba.replay(rows)
        rows[0]["deltas"][0] = 0
        rows[0]["weights"] = [[.1]*8]*48
        with self.assertRaises(ValueError):
            ba.replay(rows)

    def test_population_and_holm(self):
        qs = ba.questions()
        values = []
        for i,q in enumerate(qs):
            g = ba.expected(q)
            d = {k:g for k in ba.CANDIDATES+ba.READERS}
            if i%2==0:
                d["F"] = "11" if g!="11" else "22"
            values.append(ba.measure(q,d))
        z = ba.summarize(qs,values)
        self.assertEqual(z["effects"]["F"]["wins"],192)
        self.assertEqual(z["effects"]["F"]["n"],384)
        self.assertEqual(z["effects"]["F"]["p"],2**-191)
        self.assertIsNone(z["effects"]["conditional"])
        self.assertEqual(ba.holm({"conditional":{"p":.03},"O":{"p":.01}}),{"conditional":.03,"O":.02})
        self.assertEqual(ba.holm({"conditional":{"p":.03},"O":{"p":.04}}),{"conditional":.06,"O":.06})

    def test_lock(self):
        self.assertEqual(len(ba.locked()),64)
        z = ba.design_report()
        self.assertEqual(z["distinct_views"],1152)
        self.assertEqual(sum(r["unique_edits"] for r in z["domains"].values()),768)

    def test_complete_granite_grid(self):
        from replication_audit.test_divergence_audit import trace
        tr = trace()
        replay = [dict(id="fixture-"+kind+"-000",k=k,trace=tr,deltas=[0,0,.1,.2],weights=[[.125]*8]*48)
                  for kind in ba.HEADS for k in ("r1","s1")]
        rows = []
        for q in ba.questions():
            g = ba.expected(q)
            x,y = [a for a in "123456789" if a not in g][:2]
            preds = {k:x+y for k in ba.CANDIDATES+ba.READERS+ba.EXTRA}
            preds.update(o0=g[0]+y,r1=x+g[1],R=g,V=g,M2=g,
                         C0=ba.expected(ba.edit(q,0)),C1=ba.expected(ba.edit(q,1)))
            base = {"logic":96,"docs":95,"plan":89}[q["kind"]]
            groups = ba.pools(preds)
            calls = {}
            for k,v in preds.items():
                active = k in ("r1","r2","s1","s2")
                i = int(k[1]) if k in ba.CANDIDATES else 3
                calls[k] = dict(pred=v,raw=base if i<3 or k=="U" else base+37,
                                inp=base if i<3 else base+37,out=12,seconds=.1,
                                prompt=ba.sha(ba.render(q,k,groups).encode()),
                                seed=ba.seed("sample",q["id"],i),prob=[.8,.9],
                                route=ba.seed("dispatch",q["id"],i) if active else None,
                                changed=48 if active else 0,trace=tr if active else [])
            rows.append(dict(id=q["id"],calls=calls))
        result = ba.granite(dict(version=ba.locked(),replay=replay,rows=rows))
        self.assertEqual(result["totals"]["specific"],384)
        self.assertEqual(result["effects"]["F"]["wins"],384)
        self.assertEqual(result["charged"]["R"]["calls"],1536)
        self.assertEqual(result["cost"]["r1"]["dispatch"],384*48)
        self.assertEqual(result["domains"]["docs"]["specific"],128)

    def test_second_reader_sources(self):
        q = ba.questions()[0]
        g = ba.expected(q)
        x,y = [a for a in "123456789" if a not in g][:2]
        p = [g[0]+y,x+g[1],x+y]
        source = dict(o0=p[0],o1=p[1],o2=p[2],r1=p[1],r2=p[2])
        local = dict(source,r2=g)
        groups = ba.transfer_groups("minimind",source,local)
        self.assertEqual(groups,{"R":p,"O":p,"N":p,"T":[p[0],p[1],g]})
        self.assertNotIn("T",ba.transfer_groups("qwen",source,local))
        self.assertEqual(len(ba.transfer_reads(q,groups)),29)
        self.assertEqual(ba.transfer_text(q,"T",groups),ba.synthesis(q,groups["T"]))
        self.assertEqual(ba.transfer_text(q,"OM1",groups),ba.synthesis(q,p,"mask1"))
        self.assertEqual(ba.transfer_text(q,"NC1",groups),ba.synthesis(ba.edit(q,1),p))

    def test_minimind_dispatch(self):
        valid = [[pos,[0,1],[0,2]] for _ in range(8) for pos in (14,19)]
        self.assertEqual(ba.mini_dispatch(valid,14,19),16)
        for bad in (valid[:-1],valid[::-1],[[14,[0,1],[0,4]]]+valid[1:],
                    [[14,[1,2],[0,2]]]+valid[1:],[[14,[0,1],[0,0]]]+valid[1:]):
            with self.assertRaises(ValueError):
                ba.mini_dispatch(bad,14,19)

    def test_secondary_causal_metrics(self):
        q = ba.questions()[0]
        g = ba.expected(q)
        x,y = [a for a in "123456789" if a not in g][:2]
        p = [g[0]+y,x+g[1],x+y]
        groups = {"N":p}
        d = {k:x+y for k in ba.transfer_reads(q,groups)}
        d.update(N=g,NV=g,NM2=g,NC0=ba.expected(ba.edit(q,0)),NC1=ba.expected(ba.edit(q,1)))
        z = ba.transfer_metrics(q,groups,d)
        self.assertTrue(z["N_specific"])
        self.assertTrue(z["N_reverse"] and z["N_reversed"])
        d["N"] = x+y
        z = ba.transfer_metrics(q,groups,d)
        self.assertTrue(z["N_reverse"])
        self.assertFalse(z["N_reversed"])
        del d["NC0"]
        with self.assertRaises(ValueError):
            ba.transfer_metrics(q,groups,d)

    def test_copy_cutoff_and_empty_denominator(self):
        qs = ba.questions()
        values = []
        for q in qs:
            gold = ba.expected(q)
            groups = {k:[gold]*3 for k in "ORN"}
            d = {k:gold for k in ba.transfer_reads(q,groups)}
            values.append(ba.transfer_metrics(q,groups,d))
        outcome = ba.transfer_summary("qwen",qs,values)
        self.assertIsNone(outcome["effects"]["R-conditional"])
        self.assertEqual(outcome["effects"]["R-F"]["both"],384)
        self.assertEqual(outcome["effects"]["N-F"]["p"],1)
        self.assertNotIn("T-N",outcome["effects"])

    def test_transfer_row_budgets(self):
        q = next(q for q in ba.questions() if q["kind"]=="logic")
        g = ba.expected(q)
        granite = dict.fromkeys(["o0","o1","o2","r1","r2"],g)
        for model,width,h,t,gap in (("minimind",84,8,4,37),("qwen",101,5,4,35)):
            names = ["o0","o1","o2"]+(["r1","r2"] if model=="minimind" else [])
            groups = ba.transfer_groups(model,granite,granite)
            calls = {}
            for k in set(names)|ba.transfer_reads(q,groups):
                route = k in ("r1","r2")
                i = int(k[1]) if k in names else 3
                tr = [[pos,[0,3],[0,2]] for _ in range(8) for pos in (width+h-1,width+h+t)] if route else []
                calls[k] = dict(pred=g,out=h+t+2,seed=ba.seed("sample",q["id"],i),seconds=.1,
                                raw=width if k=="U" or i<3 else width+gap,inp=width if i<3 else width+gap,
                                trace=tr,route=ba.seed("dispatch",q["id"],i) if route else None,
                                prompt=ba.sha(ba.transfer_text(q,k,groups).encode()),prob=[.7,.6])
            rows = [dict(id=q["id"],calls=calls)]
            v,cost = ba.transfer_rows(model,[q],rows,{q["id"]:granite},[h,t])
            self.assertTrue(v[0]["N"])
            self.assertEqual(cost["R"]["inp"],width+gap)
            if model=="minimind":
                self.assertEqual(cost["r1"]["changed"],16)
            calls["R"]["seed"] += 1
            with self.assertRaises(ValueError):
                ba.transfer_rows(model,[q],rows,{q["id"]:granite},[h,t])

    def test_external_calibration(self):
        import random
        pairs = random.Random(16093).sample([str(i)+str(j) for i in range(1,10) for j in range(1,10)],24)
        qwen = dict(delta=.001,cache_delta=.003,copy=pairs,frame=[5,4])
        self.assertEqual(ba.transfer_calibration("qwen",qwen),24)
        with self.assertRaises(ValueError):
            ba.transfer_calibration("qwen",dict(qwen,cache_delta=.3))
        layers = [dict(layer=f"model.layers.{j}.mlp.",counts=[14]*4,dispatch_matches=True,last_experts=[3,0])
                  for j in range(8)]
        probe = dict(tokens=28,top_k=2,shared=1,layers=layers,dispatch_matches=True,
                     revision="72268267a8f778df4c8caf2947df5e2d6a499938")
        mini = dict(delta=.02,logit_change=1.,changed=32,replay=True,copy=pairs,frame=[8,4],
                    traces=[[[55,[2,3],[2,1]] for _ in range(8)] for _ in range(4)],dispatch=probe)
        self.assertEqual(ba.transfer_calibration("minimind",mini),24)
        with self.assertRaises(ValueError):
            ba.transfer_calibration("minimind",dict(mini,changed=30))
        layers[0]["counts"] = [14,12,15,14]
        with self.assertRaises(ValueError):
            ba.transfer_calibration("minimind",mini)

    def test_matched_transfer_cost(self):
        def stats(seconds,inp,out):
            return dict(calls=384,inp=inp*384,out=out*384,seconds=seconds)
        local = {k:stats(12,84,14) for k in ("o0","o1","o2","r1","r2")}
        local.update({k:stats(21,121,14) for k in ("F","U","R","O","N","T")})
        upstream = {k:stats(10,96,12) for k in ("o0","o1","o2","r1","r2")}
        costs = ba.transfer_charges("minimind",local,upstream)
        self.assertEqual(costs["R"]["F"]["seconds"],51)
        self.assertEqual(costs["N"]["F"]["seconds"],57)
        self.assertEqual(costs["T"]["T"]["calls"],1536)
        self.assertEqual(costs["N"]["U"]["out"],384*4*14)
        local["U"]["inp"] -= 1
        with self.assertRaises(ValueError):
            ba.transfer_charges("minimind",local,upstream)
