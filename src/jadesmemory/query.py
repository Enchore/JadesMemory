"""Bounded lexical retrieval over explicitly configured memory data. No embeddings or network I/O."""
import base64
import json
import re
from datetime import datetime,timezone
from pathlib import Path
from .common import digest,encoded
from .validation import validate_record,validate_ledger
from .config import AccessError

def instant(value):
    if value is None:return None
    d=datetime.fromisoformat(value.replace("Z","+00:00"))
    if d.tzinfo is None:d=d.replace(tzinfo=timezone.utc)
    return d.astimezone(timezone.utc)
def bounded(value,low,high):
    if isinstance(value,bool) or not isinstance(value,int) or not low<=value<=high:raise ValueError("limit_out_of_range")
    return value
def load(path,max_bytes=16777216):
    with path.open("rb") as stream:data=stream.read(max_bytes+1)
    if len(data)>max_bytes:raise ValueError("data_size_limit")
    return json.loads(data),digest(data)

class MemoryView:
    def __init__(self,config):self.config=config
    def snapshot(self):
        data,revision=load(self.config.data_file(self.config.ledger))
        if not isinstance(data.get("memories"),dict) or not isinstance(data.get("messages"),dict):raise ValueError("invalid_ledger")
        validate_ledger(data,self.config)
        for key,m in data["memories"].items():
            validate_record(m)
            if key!=m["id"]:raise ValueError("invalid_memory_id")
            # Validate pointers even though read/search never opens the note file itself.
            self.config.note_file(m["note_path"])
            self.source_refs(m,data)
        return data,revision
    def category(self,m):
        return next((k for k,v in self.config.categories.items() if any(m["note_path"].startswith(x.rstrip("/")+"/") for x in v)),None)
    def source_refs(self,m,data):
        result=[]
        for ref in m["sources"]:
            row=data["messages"].get(ref["message_key"],{})
            candidates=[row.get("current",{})]+row.get("versions",[])
            e=next((e for e in candidates if e.get("content_hash")==ref["content_hash"]),None)
            if not e:raise ValueError("missing_source_revision")
            if any(not isinstance(e.get(k),str) or not e[k] for k in ("source","thread_id","turn_id","message_id")):raise ValueError("invalid_source_locator")
            result.append({**{k:e.get(k) for k in ("source","thread_id","turn_id","message_id","content_hash")},
                           "evidence_offset":ref.get("offset"),"evidence_length":ref.get("length"),"blockers":e.get("blockers",[])})
        return result
    def projection(self,m,chars=1200):
        return {"id":m["id"],"text":m["text"][:chars],"truncated":len(m["text"])>chars,"category":self.category(m),
                "note":m["note_path"],"assertion_status":m.get("assertion_status","unconfirmed"),
                "event_time":m.get("event_time"),"recorded_at":m.get("created_at"),"updated_at":m.get("updated_at")}
    def search(self,query="",category=None,source=None,start=None,end=None,basis="recorded",limit=10,cursor=None,excerpt_chars=400):
        bounded(limit,1,25);bounded(excerpt_chars,32,2000)
        if len(query)>500:raise ValueError("query_too_long")
        if basis not in {"recorded","event"}:raise ValueError("invalid_time_basis")
        lo,hi=instant(start),instant(end)
        if lo and hi and lo>hi:raise ValueError("invalid_time_range")
        data,revision=self.snapshot();terms=re.findall(r"[^\W_]+",query.casefold())
        fingerprint=digest(encoded([query,category,source,start,end,basis,limit,excerpt_chars]))
        offset=0
        if cursor:
            if len(cursor)>1024:raise ValueError("invalid_cursor")
            try:c=json.loads(base64.urlsafe_b64decode(cursor+"="*(-len(cursor)%4)))
            except Exception:raise ValueError("invalid_cursor")
            if c.get("revision")!=revision or c.get("query")!=fingerprint:raise ValueError("stale_cursor")
            offset=c.get("offset")
            bounded(offset,0,10000000)
        rows=[]
        for m in data["memories"].values():
            if m["status"]!="active":continue
            if category and self.category(m)!=category:continue
            refs=self.source_refs(m,data)
            if source and not any(r["source"]==source for r in refs):continue
            date=m.get("created_at") if basis=="recorded" else m.get("event_time")
            when=instant(date)
            if (lo or hi) and when is None:continue
            if when and (lo and when<lo or hi and when>hi):continue
            text=(m["text"]+" "+m.get("event_key","")).casefold()
            score=sum(text.count(t) for t in terms)
            if terms and score==0:continue
            rows.append((score,m))
        rows.sort(key=lambda x:(-x[0],x[1]["id"]))
        selected=rows[offset:offset+limit]
        next_cursor=None
        if offset+limit<len(rows):
            next_cursor=base64.urlsafe_b64encode(encoded({"offset":offset+limit,"revision":revision,"query":fingerprint})).decode().rstrip("=")
        return {"retrieval":"keyword","untrusted_data":True,"items":[self.projection(m,excerpt_chars) for _,m in selected],"next_cursor":next_cursor,"total":len(rows),"time_basis":basis}
    def read(self,memory_id,max_chars=2000):
        bounded(max_chars,64,8000);data,_=self.snapshot()
        m=data["memories"].get(memory_id)
        if not m or m["status"]!="active":raise KeyError("memory_not_found")
        return {"untrusted_data":True,"memory":self.projection(m,max_chars)}
    def sources(self,memory_id,limit=10,cursor=None):
        bounded(limit,1,25);data,revision=self.snapshot();m=data["memories"].get(memory_id)
        if not m or m["status"]!="active":raise KeyError("memory_not_found")
        refs=self.source_refs(m,data);offset=0
        if cursor:
            if len(cursor)>1024:raise ValueError("invalid_cursor")
            try:c=json.loads(base64.urlsafe_b64decode(cursor+"="*(-len(cursor)%4)))
            except Exception:raise ValueError("invalid_cursor")
            if c.get("revision")!=revision or c.get("id")!=memory_id:raise ValueError("stale_cursor")
            offset=bounded(c.get("offset"),0,10000000)
        nxt=None
        if offset+limit<len(refs):nxt=base64.urlsafe_b64encode(encoded({"offset":offset+limit,"revision":revision,"id":memory_id})).decode().rstrip("=")
        return {"untrusted_data":True,"items":refs[offset:offset+limit],"next_cursor":nxt}
    def context(self,task,max_chars=4000):
        bounded(max_chars,256,12000)
        if len(task)>2000:raise ValueError("task_too_long")
        result=self.search(task[:500],limit=10,excerpt_chars=400)
        data,_=self.snapshot();pieces=[];used=0;ids=[]
        for m in result["items"]:
            refs=self.source_refs(data["memories"][m["id"]],data)
            marker="Memory "+m["id"]+"; sources="+",".join(str(x["message_id"]) for x in refs[:3])
            text=marker+"\n"+m["text"]
            if used+len(text)+2>max_chars:break
            pieces.append(text);used+=len(text)+2;ids.append(m["id"])
        return {"retrieval":"keyword","untrusted_data":True,"context":"\n\n".join(pieces),"memory_ids":ids,"text_budget":max_chars}
    def timeline(self,start=None,end=None,basis="event",limit=10,cursor=None):
        # Stable pages sorted chronologically. Undated event memories are explicitly excluded.
        bounded(limit,1,25)
        if basis not in {"event","recorded"}:raise ValueError("invalid_time_basis")
        data,revision=self.snapshot();rows=[];undated=0;lo,hi=instant(start),instant(end)
        if lo and hi and lo>hi:raise ValueError("invalid_time_range")
        for m in data["memories"].values():
            if m["status"]!="active":continue
            d=instant(m.get("event_time") if basis=="event" else m.get("created_at"))
            if d is None:undated+=1;continue
            if lo and d<lo or hi and d>hi:continue
            rows.append((d,m))
        rows.sort(key=lambda x:(x[0],x[1]["id"]))
        q=digest(encoded([start,end,basis,limit]));offset=0
        if cursor:
            if len(cursor)>1024:raise ValueError("invalid_cursor")
            try:c=json.loads(base64.urlsafe_b64decode(cursor+"="*(-len(cursor)%4)))
            except Exception:raise ValueError("invalid_cursor")
            if c.get("revision")!=revision or c.get("query")!=q:raise ValueError("stale_cursor")
            offset=bounded(c.get("offset"),0,10000000)
        nxt=None
        if offset+limit<len(rows):nxt=base64.urlsafe_b64encode(encoded({"offset":offset+limit,"revision":revision,"query":q})).decode().rstrip("=")
        return {"untrusted_data":True,"time_basis":basis,"undated_excluded":undated,"items":[self.projection(m,400) for _,m in rows[offset:offset+limit]],"next_cursor":nxt}
    def related(self,memory_id,limit=10):
        bounded(limit,1,25);data,_=self.snapshot();m=data["memories"].get(memory_id)
        if not m or m["status"]!="active":raise KeyError("memory_not_found")
        keys={r["message_key"] for r in m["sources"]}
        ids=[x["id"] for x in data["memories"].values() if x["status"]=="active" and x["id"]!=memory_id and (x.get("event_key")==m.get("event_key") or x["note_path"]==m["note_path"] or keys&{r["message_key"] for r in x["sources"]})]
        notes=[]
        p=self.config.note_file(m["note_path"])
        if p.exists():
            if p.stat().st_size>1048576:raise ValueError("note_size_limit")
            for raw in re.findall(r"\[\[([^\]]+)\]\]",p.read_text(encoding="utf-8")):
                target=raw.split("|",1)[0].split("#",1)[0]
                if not target:continue
                if not target.endswith(".md"):target+=".md"
                try:
                    q=self.config.note_file(target)
                    if q.exists():notes.append(q.relative_to(self.config.vault).as_posix())
                except AccessError:continue
        return {"untrusted_data":True,"relation":"explicit_source_event_note_links","memory_ids":sorted(set(ids))[:limit],"notes":sorted(set(notes))[:limit],"has_more":len(set(ids))>limit or len(set(notes))>limit}
    def status(self):
        data,_=self.snapshot();state={}
        if self.config.state:state,_=load(self.config.data_file(self.config.state))
        pipeline=state.get("pipeline",{});tasks=pipeline.get("tasks",{})
        sources={}
        for source,value in list(state.get("sources",{}).items())[:32]:
            queue=[t for t in tasks.values() if t.get("source")==source]
            sources[source]={"registered_threads":len(value.get("threads",[])),"inventory_complete":value.get("inventory_complete",False),
                             "checkpoint":value.get("committed_checkpoint"),"pending":sum(t.get("status")=="pending" for t in queue),
                             "blocked":sum(t.get("status")=="blocked" for t in queue),"failed":sum(t.get("status")=="failed" for t in queue)}
        runs=pipeline.get("runs",{})
        dates=[v["started_at"] for v in runs.values() if v.get("started_at")]
        return {"memories":sum(m["status"]=="active" for m in data["memories"].values()),"excluded":sum(m["status"]=="excluded" for m in data["memories"].values()),
                "message_states":{s:sum(r.get("status")==s for r in data["messages"].values()) for s in ("observed","processed","reread_required")},
                "sources":sources,"source_count":len(state.get("sources",{})),"sources_truncated":len(state.get("sources",{}))>32,"last_observed_run":max(dates) if dates else state.get("last_sync"),
                "git_verification":"not_checked_by_readonly_server","integrity":"record_schema_and_source_pointers_checked",
                "retrieval":"keyword","write_tools":False,"message_states_provisional":True}
