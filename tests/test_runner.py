import sys,tempfile,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from run_tests import bounded_run
class RunnerTests(unittest.TestCase):
 def test_timeout_cleanup(self):
  with tempfile.TemporaryDirectory() as path:
   code,output=bounded_run([sys.executable,"-c","import time;time.sleep(30)"],path,timeout=0.5)
   self.assertEqual(code,124);self.assertIn("terminated",output)
 def test_normal_exit(self):
  with tempfile.TemporaryDirectory() as path:
   self.assertEqual(bounded_run([sys.executable,"-c","print('synthetic-ok')"],path,timeout=10),(0,"synthetic-ok\n"))
