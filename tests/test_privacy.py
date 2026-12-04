import tempfile,unittest,hashlib,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from privacy_check import inspect
class PrivacyTests(unittest.TestCase):
 def scan(self,text,listed=True):
  with tempfile.TemporaryDirectory() as tmp:
   root=Path(tmp);f=root/"example.txt";f.write_text(text,encoding="utf-8")
   manifest={"files":[{"path":"example.txt","sha256":hashlib.sha256(f.read_bytes()).hexdigest()}] if listed else []}
   return inspect(root,manifest)
 def test_absolute_path(self):self.assertTrue(self.scan("C:"+chr(92)+"fictional"))
 def test_unlisted(self):self.assertTrue(self.scan("synthetic",False))
 def test_https_not_drive(self):self.assertEqual(self.scan("https://example.invalid/docs"),[])
 def test_private_key_header(self):self.assertTrue(self.scan("-----BEGIN "+"PRIVATE KEY-----"))

 def test_manifest_is_scanned_without_self_hash(self):
  with tempfile.TemporaryDirectory() as tmp:
   root=Path(tmp);(root/"release-files.json").write_text("C:"+chr(92)+"fictional",encoding="utf-8")
   self.assertTrue(inspect(root,{"files":[]}))
 def test_runtime_artifact_denied_even_if_listed(self):
  with tempfile.TemporaryDirectory() as tmp:
   root=Path(tmp);folder=root/"journals";folder.mkdir();f=folder/"demo.json";f.write_text("{}",encoding="utf-8")
   manifest={"files":[{"path":"journals/demo.json","sha256":hashlib.sha256(f.read_bytes()).hexdigest()}]}
   self.assertTrue(inspect(root,manifest))
