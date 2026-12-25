import unittest
from study import *
from tokenizers import Tokenizer
class Stub:
 t=Tokenizer.from_file('cache/model/tokenizer.json')
 def encode(self,q):return self.t.encode('Q\n'+q+'\nA').ids
def dummy(m,q,tok,route=None,**kw):
 return dict(fields=['2*3=6','3*4=12','6+12=18','18'],prompt=q,token_seed=tok,route=route,out=16,inp=len(m.encode(q)),cut=False,seconds=1,peak=0,tokens=[1]*16)
class Study(unittest.TestCase):
 def test_blind(self):
  q=dict(q='Find total.',id='test-x',kind='pair',family='b')
  a=plan(q,Stub(),dummy)
  self.assertIn('free',a);self.assertIn('legacy',a)
  self.assertEqual(a,plan(dict(q,gold='4511'),Stub(),dummy))
  self.assertNotIn('4511',str(a))
  self.assertEqual(a['R2']['token_seed'],a['O2']['token_seed'])
  self.assertNotEqual(a['R2']['route'],a['R3']['route'])
  self.assertEqual(a['fresh']['token_seed'],a['hidden']['token_seed'])
  self.assertNotIn('6+12=18',a['hidden']['prompt'])
  self.assertIn('6+12=18',a['full']['prompt'])
  self.assertEqual(a['hidden']['inp'],a['neutral']['inp'])
  self.assertTrue(all(a[k]['route']==None for k in a if k not in ('R2','R3')))
  self.assertEqual(a['relay']['token_seed'],a['retry']['token_seed'])
  self.assertEqual(a['relay']['inp'],a['retry']['inp'])
  self.assertTrue(all(a[k]['inp']==a['hidden']['inp'] for k in a if k.startswith('mask')))
 def test_control(self):
  for r in json.loads((D/'data/control.json').read_text()):
   a=control(r,Stub(),dummy)
   self.assertEqual(len(set(x['inp'] for k,x in a.items() if k!='fresh')),1)
   self.assertEqual(len(a),8)
 def test_tamper(self):
  import tempfile
  with tempfile.TemporaryDirectory() as t:
   p=Path(t)/'fixture.json';write(p,{'x':1},'a')
   self.assertEqual(read(p,'a'),{'x':1})
   with self.assertRaises(ValueError):read(p,'b')
   p.write_text(p.read_text().replace('"x": 1','"x": 2'))
   with self.assertRaises(ValueError):read(p,'a')
