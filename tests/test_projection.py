import unittest
from sprint.release import project
class Release(unittest.TestCase):
 def test_redact(self):
  r=dict(id='0/00/fields',digits='276927',tail=' + 69 = 96',ended=True,next_ids=[1,2,3,4,36,41],tail_ids=[2345,3456,203])
  x=project(r)
  self.assertNotIn('tail_ids',x);self.assertNotIn('next_ids',x)
  self.assertEqual(x['tail_count'],3)
  self.assertEqual(x['expression'],[69,96])
  self.assertTrue(x['top_match'])
  self.assertTrue(x['top_digit'])
  self.assertEqual(project(dict(r,tail=' + 69 = 96 foo'))['expression'],'invalid')
