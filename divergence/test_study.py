"""Portable checks of the blinded two-view arithmetic task."""
import unittest

from divergence.study import (
    tasks, truth, candidate, synthesis, pieces, schedule, control_pair, evaluate,
    assess_controls, short_rule, report, modes,
)


class TwoView(unittest.TestCase):
    def test_population(self):
        rows = tasks()
        self.assertEqual(len(rows), 64)
        self.assertEqual(len({q["id"] for q in rows}), 64)
        self.assertEqual(len({tuple(sorted(truth(q))) for q in rows}), 64)
        self.assertEqual(rows, tasks())
        self.assertEqual(sum(q["reverse"] for q in rows), 32)
        self.assertEqual(len({tuple(sorted(truth(q))) for q in rows + tasks("development")}), 80)
        for q in rows:
            a, b = truth(q)
            self.assertTrue(10 <= a < 50 and 10 <= b < 50 and a != b)
            self.assertLess(a + b + 8, 100)
            self.assertTrue(0 < abs(a - b) and abs(a - b) not in [3, 5])

    def test_expressions_are_equivalent_and_nongold(self):
        import re
        for q in tasks():
            a, b = truth(q)
            for i in [0, 1]:
                p = candidate(q, i)
                expr = pieces(q, i)
                self.assertEqual(len(expr), 3)
                for j, (label, expected) in enumerate(zip(expr, [a, b])):
                    numbers = [int(x) for x in re.findall(r'\d+', label)]
                    self.assertEqual(len(numbers), 2 if i == j else 3)
                    self.assertEqual(sum(numbers[:2]) - sum(numbers[2:]), expected)
                    self.assertIn(label.split(' = ')[1], p)
                self.assertTrue({a, b, a + b}.isdisjoint(map(int, re.findall(r'\d+', p))))
                self.assertEqual(p, candidate(dict(q, gold=12345678), i))
                self.assertEqual(expr[-1], pieces(None, None)[-1])
                self.assertIn('{A} + {B} = ', expr[-1])
                self.assertNotIn(str(a + b), ''.join(expr))

    def test_schedule(self):
        self.assertEqual(schedule('target', 0), {'B'})
        self.assertEqual(schedule('target', 1), {'A'})
        for i in [0,1]:
            self.assertEqual(schedule('ordinary', i), set())
            self.assertEqual(schedule('sham', i), {'cue'})
        with self.assertRaises(ValueError): schedule('bogus', 0)
        with self.assertRaises(ValueError): candidate(tasks()[0], -1)

    def test_blind_notes(self):
        q = tasks()[0]
        pair = ['11 12 23', '31 32 63']
        for mode in modes:
            p = synthesis(q, pair, mode)
            self.assertEqual(p, synthesis(dict(q, gold=12345678), ['11 12 15','31 32 16'], mode))
            self.assertNotIn('23', p)
            self.assertNotIn('63', p)
            self.assertNotIn('12345678', p)
        self.assertNotIn('11', synthesis(q, pair, 'mask0'))
        self.assertNotIn('12', synthesis(q, pair, 'mask0'))
        self.assertNotIn('31', synthesis(q, pair, 'mask1'))
        self.assertNotIn('32', synthesis(q, pair, 'mask1'))
        self.assertNotIn('11', synthesis(q, pair, 'none'))
        self.assertNotIn('32', synthesis(q, pair, 'none'))
        self.assertIn('short', synthesis(q, pair))
        self.assertNotIn('short', synthesis(q, pair, 'blind'))
        with self.assertRaises(ValueError): synthesis(q, pair, 'oops')
        with self.assertRaises(ValueError): synthesis(q, ['11 22 33', '12 2x 36'])

    def test_attribution_controls(self):
        for q in tasks():
            pair = ['11 12 23', '31 32 63']
            full = synthesis(q, pair)
            self.assertEqual(full.splitlines()[1:][::-1], synthesis(q, pair, 'reverse').splitlines()[1:])
            self.assertEqual(synthesis(q, pair, 'swap'), full.replace('(short)', '(tmp)').replace('(long)', '(short)').replace('(tmp)', '(long)'))
            for i in [0, 1]:
                expected = full
                for field in pair[i].split()[:2]:
                    expected = expected.replace(field, 'x_x')
                self.assertEqual(synthesis(q, pair, f'mask{i}'), expected)
            self.assertEqual(synthesis(q, pair, 'none').count('x_x'), 4)
            self.assertEqual(synthesis(q, pair, 'blind').count('(given)'), 4)
            self.assertIn('Use the given estimates below.', synthesis(q, pair, 'blind'))

    def test_artificial_split_and_controls(self):
        for q in tasks():
            a, b = truth(q)
            pair = control_pair(q)
            correct = f'{a} {b} {a+b}'
            self.assertEqual(short_rule(pair), correct)
            self.assertTrue(evaluate(q, pair, correct)['recovered'])
            ctl = assess_controls(q, pair, {'full':correct,'reverse':correct,'mask0':'11 11 22',
                'mask1':'11 11 22','swap':short_rule(pair, swap=True)})
            self.assertTrue(ctl['strict'])
            self.assertTrue(ctl['follows_swap'])
            self.assertIsNone(assess_controls(q, pair, {'full':correct})['strict'])
            self.assertFalse(assess_controls(q, pair, {'full':correct,'reverse':correct,'mask0':correct,
                'mask1':'11 11 22','swap':short_rule(pair,swap=True)})['strict'])

    def test_filter(self):
        q = tasks()[0]
        a, b = truth(q)
        valid = f'{a} {b} {a+b}'
        p0, p1 = control_pair(q)
        for first in [f'{a} {b} 00', f'{a} 00 {a+b}', f'{a} {a+b} 00']:
            self.assertFalse(evaluate(q, [first,p1],valid)['opportunity'])
        compensated = f'{a+1} {b-1} {a+b}'
        r = evaluate(q, [p0,p1], compensated)
        self.assertTrue(r['total_correct'])
        self.assertFalse(r['recovered'])
        self.assertFalse(r['exact'])
        self.assertTrue(evaluate(q, [p1,p0],valid)['recovered'])
        self.assertFalse(evaluate(q, [p1,p0],valid)['short_rule_exact'])
        with self.assertRaises(ValueError): evaluate(q, [p0,p1], 'bad')
        with self.assertRaises(ValueError): evaluate(q, [p0], valid)

    def test_summary(self):
        v=[]
        for q in tasks():
            pair=control_pair(q)
            v.append(evaluate(q,pair,short_rule(pair)))
        self.assertEqual(report(v)['n'],64)
        self.assertEqual(report(v)['recovered'],64)
        self.assertEqual(report(v)['conditional'],1)
        self.assertIsNone(report([])['conditional'])


if __name__ == '__main__':
    unittest.main()
