"""Host-neutral contract. A client-hosted Agent may implement it using tools it actually has."""
from typing import Protocol
class SourceAdapter(Protocol):
    def list_threads(self,*,archived:bool,cursor:str|None=None)->dict:...
    def read_page(self,*,thread_id:str,cursor:str|None=None,item_cursor:str|None=None)->dict:...
class PendingQueue:
    """Portable task merging. Full platform-specific fetching/publishing is not shipped in this candidate."""
    def __init__(self,tasks=None):self.tasks=dict(tasks or {})
    def add(self,key,request):
        if key not in self.tasks:self.tasks[key]={"request":request,"status":"pending"}
    def finish(self,key,next_key=None,next_request=None):
        if next_key and next_request is None:raise ValueError("continuation_request_required")
        self.tasks[key]["status"]="done"
        if next_key:self.add(next_key,next_request)
    def fail(self,key,code):self.tasks[key].update(status="failed",error_code=code)
