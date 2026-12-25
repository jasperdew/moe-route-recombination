"""Offline adversarial checks using invented records only."""
import copy
import unittest

from replication_audit import sprint_audit as checker


def made(job, digits, tail="", ended=True):
    return dict(id=job["id"], digits=digits, tail=tail, ended=ended,
                next_ids=[35]*6, tail_ids=[203] if ended else [42]*12)


def package(spec, records):
    result = dict(records=records, batch=len(records), prefill=33, out=17,
                  peak=2e9, seconds=0.1, with_tail=0.3)
    version = checker.sha(spec)
    return dict(version=version, batches=[dict(version=version, sha=checker.sha(result), batch=result)])


class TestSprintAudit(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.dev = checker.plan("dev")
        cls.sign = checker.plan("sign")

    def test_locked_grid(self):
        lock = checker.load_lock("dev")
        checker.validate_lock(lock, "dev", self.dev)
        self.assertEqual(len(self.dev), 1056)
        self.assertEqual(len(checker.plan("main")), 4224)
        self.assertEqual(len(self.sign), 1056)
        self.assertEqual(len({j["force"] for j in self.sign[::11]}), 96)
        mutated = copy.deepcopy(lock)
        mutated["frames"]["pipe"][9] = mutated["frames"]["eq"][9]
        with self.assertRaises(ValueError):
            checker.validate_lock(mutated, "dev", self.dev)

    def test_tail_and_exact(self):
        self.assertEqual(checker.readout("14", " + 53 = 67.", True), 67)
        self.assertEqual(checker.readout("14", "", True), 14)
        self.assertEqual(checker.readout("14", " + 53 = 88!", True), 88)
        for t in (" + 53", " or 67", " + 53 = 6789", " - 53 = 67"):
            self.assertIsNone(checker.readout("14", t, True))
        self.assertIsNone(checker.readout("14", "", False))
        self.assertEqual(checker.paired([1]*8, [0]*8)["p"], 0.0078125)
        self.assertEqual(checker.paired([0]*8, [0]*8)["p"], 1.0)

    def test_corruption(self):
        spec = checker.load_lock("dev")
        job = self.sign[0]
        record = made(job, job["force"]+"55")
        valid = package(spec, [record])
        checker.validate_data(spec, valid, [job])
        for bad in [dict(record, digits="000000"), dict(record, id="bad"),
                    dict(record, next_ids=[]), dict(record, ended=False),
                    dict(record, digits=job["force"]+"٠٠")]:
            with self.assertRaises(ValueError):
                checker.validate_data(spec, package(spec, [bad]), [job])
        for data in [package(spec, [record, record]), dict(valid, batches=[]),
                     dict(valid, version="bogus")]:
            with self.assertRaises(ValueError):
                checker.validate_data(spec, data, [job])
        valid["batches"][0]["batch"]["records"][0]["digits"] = job["force"]+"99"
        with self.assertRaises(ValueError):
            checker.validate_data(spec, valid, [job])

    def test_omission_and_readout(self):
        targets = {f"{order}{pair}": (a,b) for order in range(2)
                   for pair,(a,b) in enumerate([(14,53),(17,53),(14,58),(17,58)])}
        targets.update(A=(14,53), B=(14,53), C=(14,53))
        records = {cell: made({"id":cell}, "000000" if cell in "AB" else f"{b}{a}{a+b}")
                   for cell,(a,b) in targets.items()}
        self.assertEqual(checker.family(targets, records)["strict"], 1)
        records["00"].update(digits="145314", tail=" + 53 = 67")
        scores = checker.family(targets, records)
        self.assertEqual((scores["strict"],scores["continued"]), (0,1))
        records["B"]["ended"] = False
        self.assertEqual(checker.family(targets,records)["continued"], 0)
        records["B"]["ended"] = True
        records["00"].update(digits="155367",tail="")
        self.assertEqual(checker.family(targets,records)["strict"], 0)

    def test_fixed_operands(self):
        synthetic = {}
        for task in self.sign:
            a,b = int(task["force"][:2]),int(task["force"][2:])
            operator = task["mode"]
            ans = a+b if operator in ("eq", "word") else a-b
            synthetic[task["id"]] = made(task, f"{a}{b}{ans}")
        scores = checker.sign_statistics(self.sign, synthetic)
        self.assertEqual(scores["base"]["eq_vs_pipe_add"]["wins"],96)
        self.assertEqual(scores["request"]["eq_vs_pipe_add"]["wins"],96)
        self.assertEqual(scores["base"]["operator_switch"],96)
        self.assertEqual(scores["request"]["operator_switch"],96)
        self.assertEqual(scores["written_only"],96)

    def test_intervals(self):
        diff = checker.paired([1]*12, [0]*12)
        self.assertAlmostEqual(diff["ci"][0], 100*(2*.0125**(1/12)-1))
        self.assertEqual(diff["ci"][1],100.0)
        self.assertEqual(checker.paired([0]*12,[1]*12)["ci"][0], -100.0)

    def test_strata(self):
        fabricated = {}
        for task in self.dev:
            _,cell,mode = task["id"].split("/")
            if cell in ("A","B") or mode!="eq":
                digits = "000000"
            else:
                values = {line[0]:int(line[-2:]) for line in task["prompt"].splitlines()[1:]}
                a,b = values["A"],values["B"]
                digits = f"{a}{b}{a+b}"
            fabricated[task["id"]] = made(task,digits)
        out = checker.templates("dev", fabricated)
        self.assertTrue(out["gate"])
        self.assertEqual(out["without_inventory_gold"]["n"],24)
        self.assertEqual(out["contrasts"]["continued"]["wins"],24)
        self.assertEqual(out["modes"]["eq"]["right"],192)
        self.assertEqual([x["wins"] for x in out["styles"]], [8,8,8])
        self.assertEqual(checker.overlap("main"), [54,58,70,78,87,92,118,130,137,138,143,150,155,200,204,205])
        self.assertEqual(checker.overlap("sign"), [47])

    def test_paired_table_and_report(self):
        pair = checker.paired([1,1,1,0,0],[1,1,0,1,0])
        self.assertEqual((pair["both"],pair["neither"]),(2,1))
        checker.compare({"a":0.0,"b":[0.999999999999999]}, {"a":0.0,"b":[1.0],"other":True})
        with self.assertRaises(ValueError):
            checker.compare({"scores":{"wins":3}}, {"scores":{"wins":4}})
        with self.assertRaises(ValueError):
            checker.compare({"a":1}, {"b":2})
