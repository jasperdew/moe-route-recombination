import unittest
from binding.design import *
class Tests(unittest.TestCase):
 def test_design(self):
  fs=draw()
  self.assertEqual(len(fs),96)
  used={tuple(sorted(truth(q))) for q in tasks()+tasks('development')}
  for q in fs:
   a,b=truth(q);self.assertLess(a+b,99)
   self.assertNotIn(tuple(sorted((a,b))),used);used.add(tuple(sorted((a,b))))
   for j,target in enumerate((a,b)):
    for i in [0,1]:
     expr=expression(q,i,j)
     self.assertEqual(sum(map(int,expr.replace(' ','').replace('-','+-').split('+'))),target)
     self.assertEqual(len(expr.split()),3 if i==j else 9)
     self.assertTrue(all(str(z) not in expr for z in [a,b,a+b]))
  self.assertEqual(sum(q['reverse'] for q in fs),48)
 def test_blind(self):
  q=draw()[0];p=['12 34 46','20 33 53']
  for mode in READS:
   s=prompt(q,p,mode)
   self.assertNotIn('46',s);self.assertNotIn('53',s)
   self.assertEqual(s,prompt(dict(q,a=None,b=None),p,mode))
   self.assertEqual(s.count('x_x'),2 if 'mask' in mode else 0)
  self.assertEqual(prompt(q,p,'row.short.fwd'),prompt(q,p,'row.given.fwd'))
  self.assertEqual(prompt(q,p,'row.short.fwd'),synthesis(q,p))
 def test_roles(self):
  q=draw()[0];p=['12 34 46','20 33 53']
  for fmt in ['row','field','group']:
   k=fmt+'.given.fwd';s=prompt(q,p,k)
   rev=prompt(q,p,k.replace('fwd','rev')).splitlines()[1:]
   original=s.splitlines()[1:]
   self.assertEqual(rev,original[::-1] if fmt!='field' else [', '.join(z.split(', ')[::-1]) for z in original])
   self.assertEqual(sorted(re.findall(r'[AB] \(\w+\) = \d+',s)),sorted(re.findall(r'[AB] \(\w+\) = \d+',synthesis(q,p))))
  self.assertEqual(len(READS),18)
