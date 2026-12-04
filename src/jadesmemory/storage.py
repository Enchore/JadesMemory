import socket
import os
from pathlib import Path
import portalocker
from .common import read_json,atomic_json,atomic_bytes,digest,encoded,now

class WriteLock:
    def __init__(self,runtime):
        self.runtime=Path(runtime);self.handle=None
    def __enter__(self):
        self.runtime.mkdir(parents=True,exist_ok=True)
        self.handle=open(self.runtime/"write.lock","a+b")
        try:
            portalocker.lock(self.handle,portalocker.LOCK_EX|portalocker.LOCK_NB)
            previous=read_json(self.runtime/"owner.json",{})
            host=digest(socket.gethostname().encode())
            if previous.get("status")=="held" and previous.get("host_fingerprint")!=host:raise RuntimeError("foreign_owner_review_required")
            self.owner={"status":"held","host_fingerprint":host,"pid":os.getpid(),"started_at":now()}
            atomic_json(self.runtime/"owner.json",self.owner);return self
        except BaseException:
            self.handle.close();raise
    def __exit__(self,*exc):
        try:atomic_json(self.runtime/"owner.json",{**self.owner,"status":"released"})
        finally:portalocker.unlock(self.handle);self.handle.close()

class LedgerStore:
    """Opt-in single-ledger CAS journal. Not a replacement for a multi-file production publisher."""
    def __init__(self,config):self.config=config
    def write(self,data,expected_hash,operation_id):
        if not self.config.writes_enabled:raise PermissionError("writes_disabled")
        from .validation import validate_ledger
        validate_ledger(data,self.config)
        import re
        if not re.fullmatch(r"[a-z0-9_-]{1,80}",operation_id):raise ValueError("invalid_operation_id")
        with WriteLock(self.config.runtime):
            target=self.config.data_file(self.config.ledger)
            current=digest(target.read_bytes()) if target.exists() else None
            journal=self.config.runtime/"journals"/(operation_id+".json")
            desired=encoded(data)
            old=read_json(journal)
            entry={"before":expected_hash,"after":digest(desired),"data":data,"status":"prepared"}
            if old and (old["before"]!=entry["before"] or old["after"]!=entry["after"]):raise ValueError("operation_id_reused")
            if old and current==entry["after"]:
                atomic_json(journal,{**entry,"status":"applied"});return "replayed"
            if current!=expected_hash:raise RuntimeError("concurrent_edit")
            atomic_json(journal,entry);atomic_bytes(target,desired);atomic_json(journal,{**entry,"status":"applied"})
    def recover(self,operation_id):
        if not self.config.writes_enabled:raise PermissionError("writes_disabled")
        import re
        if not re.fullmatch(r"[a-z0-9_-]{1,80}",operation_id):raise ValueError("invalid_operation_id")
        with WriteLock(self.config.runtime):
            j=read_json(self.config.runtime/"journals"/(operation_id+".json"))
            if not j:raise ValueError("unknown_operation")
            target=self.config.data_file(self.config.ledger);current=digest(target.read_bytes()) if target.exists() else None
            if current not in {j["before"],j["after"]}:raise RuntimeError("recovery_conflict")
            if digest(encoded(j["data"]))!=j["after"]:raise ValueError("corrupt_journal")
            from .validation import validate_ledger
            validate_ledger(j["data"],self.config)
            atomic_bytes(target,encoded(j["data"]));atomic_json(self.config.runtime/"journals"/(operation_id+".json"),{**j,"status":"applied"})
