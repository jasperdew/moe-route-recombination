import unittest
from benchmark.check_release import *
class Release(unittest.TestCase):
 def test_review(self):
  self.assertEqual(check_review(),(3,3,6))
 def test_hash(self):
  import tempfile
  with tempfile.TemporaryDirectory() as d:
   f=Path(d)/'q0.json';f.write_text('{}')
   rec=f"q0 12.35 {hashlib.sha256(f.read_bytes()).hexdigest()}"
   check_hashes(Path(d),[rec],names={'q0'})
   f.write_text('{"tampered": true}')
   with self.assertRaises(ValueError):check_hashes(Path(d),[rec],names={'q0'})
 def test_wrong_score(self):
  with self.assertRaises(ValueError):verify_outcome({'records':[]})
 def test_question_seed(self):
  self.assertTrue(verify_design())
 def test_in_memory_row(self):
  from benchmark.resume import validate_row
  q=tasks()[0]
  r={'q':q,'calls':{str(i):{'text':'11 22 33'} for i in range(22)}}
  validate_row('q0',r)
  validate_row('q0',json.loads(json.dumps(r)))
  with self.assertRaises(ValueError):validate_row('q1',r)
