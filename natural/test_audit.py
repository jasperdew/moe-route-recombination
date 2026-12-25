"""Synthetic fixtures only. No model or dataset dependency."""
import unittest
from natural.audit import (reference, evidence, status, facts, equation, pool, wrong_pairs,
                           source_checks, compare, count_calls)


class AuditTest(unittest.TestCase):
    def setUp(self):
        self.ref = reference("Take 3, 5, 6 and 7.", "<<3*5=15>> <<6*7=42>> <<15+42=57>> #### 57")
        self.notes = ["FACT: 3 * 5 = 15", "FACT: 6 × 7 = 42", "FACT: no numbers"]

    def test_strict_code(self):
        for text, cut, code in [('FINAL: 57', False, 'C'), ('FINAL: 57', True, 'X'),
                                 ('FINAL: 5\nFINAL: 57', False, 'X'), ('FINAL: 57 kg', False, 'X'),
                                 ('FACT: 57\nFINAL: -1,035.5', False, 'W')]:
            self.assertEqual(status(dict(text=text, cut=cut), self.ref.target), code)

    def test_actual_evidence(self):
        self.assertEqual(facts("FACT: " + 'a'*181 + "\nFACT: b\nFACT: FINAL: 5\nFACT: c\nFACT: d\nFACT: e"),
                         'FACT: b\nFACT: c\nFACT: d')
        self.assertEqual(self.ref.last, {15, 42})
        item = evidence(self.ref, self.notes)
        for key in ('split_any', 'split_last', 'complete', 'essential', 'verified'):
            self.assertTrue(item[key], key)
        self.assertFalse(item['leak'])
        self.assertTrue(evidence(self.ref, self.notes[:2]+['57'])['leak'])
        self.assertFalse(evidence(self.ref, self.notes[:2]+['57'])['essential'])
        self.assertFalse(evidence(self.ref, ['15 and 42', '15', '42'])['split_last'])

    def test_more_than_two_obligations(self):
        ref = reference("Use 3 5 6 7 8.", "<<3*5=15>> <<6*7=42>> <<8*8=64>> <<15+42+64=121>> #### 121")
        self.assertTrue(evidence(ref, self.notes)['split_last'])
        self.assertFalse(evidence(ref, self.notes)['complete'])
        self.assertTrue(evidence(ref, ['15 42', '42 64', '15 64'])['complete'])
        self.assertFalse(evidence(ref, ['15 42', '42 64', '15 64'])['essential'])
        self.assertFalse(evidence(self.ref, ['15','15','42'])['essential'])
        self.assertFalse(evidence(self.ref, ['15', '42', 'bad'])['verified'])
        self.assertFalse(evidence(self.ref, ['FACT: 5 + 10 = 15', self.notes[1]])['verified'])

    def test_checked_equations(self):
        self.assertIsNone(equation("1 + 1 = 7"))
        self.assertIsNone(equation("__import__('builtins') = 1"))
        self.assertIsNone(equation("2 ** 10000 = 4"))
        self.assertIsNone(equation("2/0=4"))
        self.assertIsNotNone(equation("0.1+0.2=0.3"))
        self.assertNotEqual(equation("10-3=7"), equation("10+(-3)=7"))
        self.assertEqual(equation("6×7=42"), equation("6 * 7 = 42"))
        self.assertEqual(reference('15 42', '<<3*5=15>> <<6*7=42>> <<15+42=57>> #### 57').last, set())

    def test_wrong_only_and_unequal_denominators(self):
        notes = dict(zip(('O1','O2','O3'), self.notes))
        codes = dict(O1='W', O2='W', O3='C', Oparts='C', Fresh='W')
        self.assertFalse(pool(self.ref, notes, codes, 'O')['recovered'])
        self.assertTrue(wrong_pairs(self.ref, notes, codes)['verified'])
        codes['O2'] = 'X'
        self.assertFalse(wrong_pairs(self.ref, notes, codes)['verified'])
        codes.update(O2='W', O3='W')
        self.assertTrue(pool(self.ref, notes, codes, 'O')['recovered'])
        self.assertEqual(compare([(True,True),(True,False),(False,False)]),
                         dict(n=3, both=1, ordinary_only=1, routed_only=0, neither=1))

    def test_source_alignment(self):
        calls = {k:dict(text=t) for k,t in zip(('O1','O2','O3'), self.notes)}
        calls['Fresh'] = dict(prompt='test')
        calls['Oparts'] = dict(prompt='test\n\nNotes:\n'+'\n\n'.join(reversed(self.notes)))
        source_checks(calls, 'O', [2,1,0])
        with self.assertRaises(ValueError):
            source_checks(calls, 'O', [0,1,2])
        self.assertEqual(count_calls(dict(O1='W', O4='W', P1='W', S1='W', S2='X', Rparts='C')),
                         dict(W=3, C=0, X=1))


class ArchiveTest(unittest.TestCase):
    def test_synthetic_archive(self):
        from natural.audit import inspect, summarize
        names = 'O1 O2 O3 O4 P1 P2 P3 R2 R3'.split()
        calls = {k: dict(text='FACT: '+('3*5=15' if k.endswith('1') else
                       '6*7=42' if k.endswith('2') else '13')+'\nFINAL: 0',
                         token_seed=int(k[1]), route=1 if k.startswith('R') else None, cut=False)
                 for k in names}
        calls['Fresh'] = dict(text='FINAL: 1', cut=False, prompt='test')
        for arm in 'ORP':
            calls[arm+'parts'] = dict(text='FINAL: 57' if arm=='O' else 'FINAL: 1',
                                      cut=False, prompt='test\n\nNotes:\nFACT: 3*5=15\n\nFACT: 6*7=42\n\nFACT: 13')
        data = dict(id='train-0', question='3 5 6 7', calls=calls, order=[0,1,2])
        scores = dict(id=data['id'], answer='57', codes={k:'C' if k=='Oparts' else 'W' for k in calls})
        key = dict(question=data['question'], answer='<<3*5=15>> <<6*7=42>> <<15+42=57>> #### 57')
        row = inspect(data, scores, key)
        public = summarize([row])
        self.assertEqual(public['joint']['hit']['ordinary_only'], 1)
        self.assertEqual(public['arms']['O']['hit_verified'], 1)
        self.assertEqual(public['arms']['R']['hit_verified'], 0)
        self.assertEqual(public['oracle']['all']['verified'], 1)
        self.assertNotIn('train-0', str(public))
        self.assertNotIn('3 5 6 7', str(public))
        calls['O1']['text'] = 'FINAL: 57'
        with self.assertRaises(ValueError):
            inspect(data, scores, key)


class DiagnosticTest(unittest.TestCase):
    def test_blind_proposals(self):
        from natural.audit import propose
        a, b, c = 'FACT: 3*5=15', 'FACT: 6*7=42', 'FACT: 17=19'
        self.assertTrue(propose('3 5 6 7', [a,b]))
        self.assertFalse(propose('3 5 6 7', [a,c]))
        self.assertFalse(propose('3 5 6 7', [a,a]))
        self.assertFalse(propose('3 5 6 7 15', [a,b]))

    def test_single_source(self):
        from natural.audit import deletion
        arms = '1 2 3 12 13 23 pad1 pad2 pad3 pad12 pad13 pad23 123'.split()
        calls = {k:dict(text='FINAL: 57' if k in ('pad2','123') else 'FINAL: 24', cut=False) for k in arms}
        hit = deletion(calls, 57)
        self.assertEqual(hit['single_any'], 1)
        self.assertEqual(hit['single_padded'], 1)
        self.assertEqual(hit['single_both'], 0)
        self.assertEqual(hit['single_short'], 0)
        calls['2'] = calls['pad2']
        self.assertEqual(deletion(calls, 57)['single_both'], 1)
        del calls['2']
        with self.assertRaises(ValueError):
            deletion(calls, 57)

    def test_alternate_grammar(self):
        from natural.audit import field_status
        call = dict(fields=['A', 'B', 'C', '42'], cut=False)
        self.assertEqual(field_status(call, 42), 'C')
        call['fields'][-1] = '42 meters'
        self.assertEqual(field_status(call, 42), 'X')
        call['fields'][-1] = '41'
        self.assertEqual(field_status(call, 42), 'W')
        call['cut'] = True
        self.assertEqual(field_status(call, 42), 'X')


if __name__ == '__main__':
    unittest.main()
