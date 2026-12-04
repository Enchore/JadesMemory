import os,sys,json,subprocess,unittest
import test_memory as fixtures
ROOT=fixtures.ROOT
from jadesmemory.common import atomic_json
from jadesmemory.config import Config
from jadesmemory.storage import WriteLock

class CrashTests(unittest.TestCase):
 setUp=fixtures.Fixture.setUp
 tearDown=fixtures.Fixture.tearDown
 def environment(self):
  env={**os.environ,"PYTHONDONTWRITEBYTECODE":"1","PYTHONIOENCODING":"utf-8"}
  env["PYTHONPATH"]="" if os.environ.get("JADESMEMORY_TEST_INSTALLED")=="1" else str(ROOT/"src")
  return env
 def test_hard_exit_prepared_journal_and_recovery(self):
  self.settings.update(writes_enabled=True);atomic_json(self.config,self.settings)
  cfg=Config.load(self.config);target=cfg.data_file(cfg.ledger);before=target.read_bytes()
  code="import os,json;from jadesmemory.config import Config;from jadesmemory.storage import LedgerStore;import jadesmemory.storage as s;from jadesmemory.common import digest;cfg=Config.load("+repr(str(self.config))+");p=cfg.data_file(cfg.ledger);d=json.loads(p.read_bytes());next(iter(d['memories'].values()))['text']='Synthetic crash recovery';s.atomic_bytes=lambda *a,**k:os._exit(86);LedgerStore(cfg).write(d,digest(p.read_bytes()),'demo-crash')"
  result=subprocess.run([sys.executable,"-B","-c",code],env=self.environment(),capture_output=True,timeout=20)
  self.assertEqual(result.returncode,86);self.assertEqual(target.read_bytes(),before)
  journal=cfg.runtime/"journals/demo-crash.json";self.assertEqual(json.loads(journal.read_text(encoding="utf-8"))["status"],"prepared")
  recover="from jadesmemory.config import Config;from jadesmemory.storage import LedgerStore;LedgerStore(Config.load("+repr(str(self.config))+")).recover('demo-crash')"
  for i in range(2):
   result=subprocess.run([sys.executable,"-B","-c",recover],env=self.environment(),capture_output=True,timeout=20)
   self.assertEqual(result.returncode,0)
   if i==0:after=target.read_bytes();self.assertNotEqual(after,before)
   else:self.assertEqual(target.read_bytes(),after)
 def test_real_process_lock_exclusion(self):
  runtime=self.base/"runtime"
  code="from jadesmemory.storage import WriteLock\nwith WriteLock("+repr(str(runtime))+"):pass"
  with WriteLock(runtime):
   result=subprocess.run([sys.executable,"-B","-c",code],env=self.environment(),capture_output=True,timeout=20)
   self.assertNotEqual(result.returncode,0)
  result=subprocess.run([sys.executable,"-B","-c",code],env=self.environment(),capture_output=True,timeout=20)
  self.assertEqual(result.returncode,0)
