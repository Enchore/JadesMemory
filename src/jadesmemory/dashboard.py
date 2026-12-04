"""A derived Markdown view, not an authoritative state or a writer."""
from datetime import datetime,timezone
from html import escape
def render(view,verification=None):
    state=view.status()
    rows=["---","type: generated-memory-dashboard","generated_at: "+datetime.now(timezone.utc).isoformat(),"memory_count: "+str(state["memories"]),"tags: [memory-dashboard]","---","",
          "# Memory Dashboard","","Generated from configured authoritative data. Do not edit counts here.","",
          "- Last observed run: "+str(state["last_observed_run"]),
          "- Active memories: "+str(state["memories"]),
          "- Retrieval: keyword; semantic embeddings are not enabled.",
          "- Git verification: "+str((verification or {}).get("status",state["git_verification"])),
          "- Source completeness below is reported, not assumed.","",
          "| Source | Registered threads | Pending | Blocked | Failed | Complete inventory |",
          "| --- | ---: | ---: | ---: | ---: | --- |"]
    def cell(v):return escape(str(v).replace("|","/").replace("\n"," ").replace("\r"," ").replace("[","(").replace("]",")")[:100],quote=True)
    for source,s in state["sources"].items():
        rows.append("| "+" | ".join(cell(x) for x in (source,s["registered_threads"],s["pending"],s["blocked"],s["failed"],s["inventory_complete"]))+" |")
    rows+=["","## Recently recorded memories",""]
    data,_=view.snapshot()
    recent=sorted((m for m in data["memories"].values() if m["status"]=="active"),key=lambda m:m.get("created_at",""),reverse=True)[:10]
    for m in recent:
        rows.append("- [["+m["note_path"]+"|"+cell(m.get("event_key",m["id"]))+"]]")
    rows+=["","## Recently updated memories",""]
    for m in sorted((m for m in data["memories"].values() if m["status"]=="active"),key=lambda x:x.get("updated_at",""),reverse=True)[:5]:rows.append("- [["+m["note_path"]+"]] — "+cell(m.get("updated_at","unknown")))
    rows+=["","## Categories",""]
    counts={}
    for m in data["memories"].values():
        if m["status"]=="active":
            category=view.category(m) or "unclassified";counts[category]=counts.get(category,0)+1
    for k,v in sorted(counts.items()):rows.append("- "+cell(k)+": "+str(v))
    rows+=["","Message counts are observations, not a claim that all history was processed.","Unknown event dates remain unknown. This generated note does not copy memory bodies."]
    return "\n".join(rows)+"\n"
