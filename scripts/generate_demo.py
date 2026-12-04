"""Generate only fictional, deterministic demonstration data. Never inspect a real Vault."""
from pathlib import Path
import sys,os
if os.environ.get("JADESMEMORY_TEST_INSTALLED")!="1":sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"src"))
import json,uuid
from jadesmemory.core import MemoryCore
from jadesmemory.envelope import make
from jadesmemory.common import encoded
def generate(root):
    root=Path(root);core=MemoryCore();stamp="2030-04-12T10:00:00+00:00"
    examples=[("moon","Example Person observed the Moon with a cardboard telescope.","Notes/Journal/Moon.md","2030-04-11T20:00:00+00:00"),
              ("garden","Example Person planted mint in a blue pot.","Notes/Journal/Garden.md","2030-04-12T09:00:00+00:00"),
              ("lesson","Example Person practiced the fictional Lunari alphabet.","Notes/Learning/Lesson.md",None)]
    for name,text,path,event in examples:
        e=make("demo-chat","demo-thread-"+name,"demo-turn-"+name,"demo-message-"+name,text,1000)
        e["captured_at"]=stamp;core.observe(e,text)
        mid=core.propose("demo-"+name,text,path,[{"message_key":e["message_key"],"quote":text}])
        m=core.data["memories"].pop(mid);m["id"]=str(uuid.uuid5(uuid.NAMESPACE_URL,"urn:jadesmemory:demo:"+name))
        m["created_at"]=stamp;m["updated_at"]=stamp;m["event_time"]=event;core.data["memories"][m["id"]]=m
        p=root/path;p.parent.mkdir(parents=True,exist_ok=True)
        p.write_text("---\ntype: memory\ntags: [memory, fictional]\n---\n\n# Fictional "+name+"\n\n"+text+"\n\n[[Notes/Journal/Moon]]\n",encoding="utf-8",newline="\n")
    p=root/"System/memory-ledger.json";p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(encoded(core.data))
    state={"last_sync":stamp,"sources":{"demo-chat":{"threads":[{"id":"demo-thread-moon"},{"id":"demo-thread-garden"},{"id":"demo-thread-lesson"}],"inventory_complete":False,"committed_checkpoint":None}},
           "pipeline":{"tasks":{"demo-task":{"source":"demo-chat","status":"pending"}},"runs":{}}}
    (root/"System/sync-state.json").write_bytes(encoded(state))
if __name__=="__main__":generate(Path(__file__).resolve().parents[1]/"examples/demo-vault")
