"""Structured memory operations. No chat service API, network client, or arbitrary file writer."""
import copy
import json
import uuid
from .common import content_hash,now
from .envelope import validate

def empty():
    return {"schema_version":1,"messages":{},"memories":{},"exclusions":[]}
class MemoryCore:
    def __init__(self,data=None):
        self.data=copy.deepcopy(data if data is not None else empty());self.texts={}
    def observe(self,envelope,text):
        validate(envelope)
        if content_hash(text)!=envelope["content_hash"]:raise ValueError("source_hash_mismatch")
        key=envelope["message_key"];self.texts[key]=text;old=self.data["messages"].get(key)
        if old and old["current"]["content_hash"]==envelope["content_hash"]:return "duplicate"
        if old:
            old["versions"].append(old["current"]);old.update(current=copy.deepcopy(envelope),status="reread_required")
            return "modified"
        self.data["messages"][key]={"current":copy.deepcopy(envelope),"versions":[],"status":"observed"};return "new"
    def propose(self,event_key,text,note_path,evidence,assertion="user_stated",memory_id=None,correction=False):
        if not text or not event_key or not evidence:raise ValueError("memory_and_evidence_required")
        keys={x["message_key"] for x in evidence}
        if any(keys&set(x["message_keys"]) or event_key in x["event_keys"] for x in self.data["exclusions"]):raise ValueError("excluded")
        refs=[]
        for ref in evidence:
            key=ref["message_key"];raw=self.texts.get(key);row=self.data["messages"].get(key)
            if raw is None or not row or not ref["quote"] or ref["quote"] not in raw:raise ValueError("evidence_not_verified")
            if assertion=="user_stated" and row["current"]["role"]!="user":raise ValueError("not_user_evidence")
            refs.append({"message_key":key,"content_hash":row["current"]["content_hash"],"quote_hash":content_hash(ref["quote"]),"offset":raw.index(ref["quote"]),"length":len(ref["quote"])})
        if assertion not in {"user_stated","agent_reported","inferred","unconfirmed"}:raise ValueError("invalid_assertion")
        existing=self.data["memories"].get(memory_id) if memory_id else next((m for m in self.data["memories"].values() if m["event_key"]==event_key),None)
        if memory_id and existing is None:raise ValueError("unknown_memory")
        if existing:
            if existing["status"]!="active":raise ValueError("excluded")
            newrefs=[r for r in refs if r not in existing["sources"]]
            if existing["text"]==text and not newrefs:return existing["id"]
            if existing["text"]!=text and not correction:raise ValueError("explicit_correction_required")
            existing["history"].append({k:copy.deepcopy(existing[k]) for k in ("revision","text","sources","updated_at")})
            existing.update(text=text,revision=existing["revision"]+1,updated_at=now(),assertion_status=assertion);existing["sources"].extend(newrefs);return existing["id"]
        mid=str(uuid.uuid4());self.data["memories"][mid]={"id":mid,"revision":1,"status":"active","event_key":event_key,"text":text,
            "note_path":note_path,"assertion_status":assertion,"event_time":None,"sources":refs,"history":[],"created_at":now(),"updated_at":now()}
        return mid
    def exclude(self,intent,evidence_key,memory_ids,confirmed=False):
        if intent!="explicit_exclusion":return "not_exclusion"
        row=self.data["messages"].get(evidence_key)
        if not confirmed or not row or row["current"]["role"]!="user" or evidence_key not in self.texts:raise ValueError("explicit_user_authorization_required")
        if not memory_ids or any(x not in self.data["memories"] for x in memory_ids):raise ValueError("known_scope_required")
        events=[self.data["memories"][x]["event_key"] for x in memory_ids]
        keys=sorted({ref["message_key"] for mid in memory_ids for ref in self.data["memories"][mid]["sources"]})
        entry={"event_keys":events,"message_keys":keys,"evidence_key":evidence_key,"confirmed_at":now()}
        if not any(x["event_keys"]==events and x["evidence_key"]==evidence_key for x in self.data["exclusions"]):self.data["exclusions"].append(entry)
        # Markdown/history remediation is separate and mandatory before a production workflow claims forgetting complete.
        for mid in memory_ids:self.data["memories"][mid].update(status="excluded",text="",history=[])
        return "excluded_pending_note_remediation"
