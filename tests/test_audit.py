import unittest
from benchmark.screen import inspect_case,draw
class Screen(unittest.TestCase):
 def test_both(self):
  ans='<<3*4=12>> <<5+6=11>> <<12+11=23>> #### 23'
  def case(*notes):return inspect_case('3 4 5 6',ans,notes)
  a=case('12','11','5')
  self.assertTrue(a['split'] and a['last_split'])
  self.assertFalse(case('11 12','11','5')['split'])
  self.assertFalse(case('11','12','23')['clean'])
  self.assertFalse(inspect_case('12',ans,['11','12','5'])['split'])
  self.assertFalse(case('112','11','5')['split'])
  self.assertFalse(case('12','11','12 11')['last_split'])
 def test_draw(self):
  rows=[dict(id=str(n),route='routed',joint=True,last_eligible=True,last_split=n<2) for n in range(10)]
  self.assertEqual(len(draw(rows,3)),5)
  self.assertEqual(draw(rows,3),draw(rows,3))
