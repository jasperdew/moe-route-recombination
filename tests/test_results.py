import unittest
from verify import read_rows, compare, validate

class PublishedResults(unittest.TestCase):
    def test_replication(self):
        rows = read_rows()
        www = [r for r in rows if r["routed"] == "WWW"]
        self.assertEqual(len(www), 343)
        self.assertEqual(compare(www, "fresh")[:4], (6, 10, 6, 10))
        self.assertEqual(compare(rows, "ordinary_parts")[:4], (31, 33, 13, 15))
        self.assertAlmostEqual(compare(www, "fresh")[-1], 0.454498291015625)

    def test_reject_dropped_or_duplicate_question(self):
        rows = read_rows()
        for changed in [rows[:-1], rows[:-1] + [rows[0]]]:
            with self.assertRaises(ValueError):
                validate(changed)

    def test_reject_invalid_score(self):
        rows = read_rows()
        for key, val in [("fresh", ""), ("routed", "WW?"), ("ordinary", "W")]:
            with self.assertRaises(ValueError):
                validate([dict(rows[0], **{key: val}), *rows[1:]])
