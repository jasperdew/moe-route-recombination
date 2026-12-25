import unittest
from unittest.mock import patch,MagicMock
import guard
class Guard(unittest.TestCase):
 def test_recover(self):
  p=MagicMock()
  p.wait.side_effect=[guard.subprocess.TimeoutExpired('job',15),0]
  p.poll.return_value=None
  q=MagicMock();q.wait.return_value=0;q.poll.return_value=0
  with patch.object(guard,'available',side_effect=[30,34,32,8,15,32,31,37,35,33]),patch.object(guard.subprocess,'Popen',side_effect=[p,q]) as run,patch.object(guard.time,'sleep'):
   self.assertEqual(guard.guard(['fixture']),0)
   self.assertEqual(run.call_count,2);p.terminate.assert_called_once()
