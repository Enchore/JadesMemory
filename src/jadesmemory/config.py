from dataclasses import dataclass,field
import json
import os
import stat
from pathlib import Path,PureWindowsPath

class AccessError(ValueError):
    pass

def resolve_member(root,relative):
    if not isinstance(relative,str) or not relative or "\\" in relative or ":" in relative or chr(0) in relative:
        raise AccessError("invalid_relative_path")
    if any(ord(c)<32 or ord(c)==127 or c in "[]|<>" for c in relative):
        raise AccessError("unsafe_note_path")
    p=Path(relative)
    if p.is_absolute() or PureWindowsPath(relative).drive or any(x in {".",".."} or x.startswith(".") for x in p.parts):
        raise AccessError("forbidden_path")
    root=Path(root).resolve()
    current=root
    for part in p.parts:
        current=current/part
        if current.exists() or current.is_symlink():
            s=current.lstat()
            if stat.S_ISLNK(s.st_mode) or getattr(s,"st_file_attributes",0)&0x400:
                raise AccessError("reparse_point_denied")
    resolved=current.resolve()
    if not resolved.is_relative_to(root):raise AccessError("outside_vault")
    return resolved

@dataclass(frozen=True)
class Config:
    vault: Path
    ledger: str
    state: str|None=None
    note_roots: tuple[str,...]=()
    categories: dict=field(default_factory=dict)
    timezone: str="UTC"
    runtime: Path|None=None
    writes_enabled: bool=False

    @classmethod
    def load(cls,path):
        path=Path(path).resolve()
        data=json.loads(path.read_text(encoding="utf-8"))
        allowed={"vault_path","ledger_path","state_path","note_roots","categories","timezone","runtime_path","writes_enabled"}
        if set(data)-allowed:raise ValueError("unknown_config_key")
        if not isinstance(data.get("vault_path"),str) or not data.get("ledger_path"):raise ValueError("explicit_vault_and_ledger_required")
        vault=Path(os.path.expandvars(os.path.expanduser(data["vault_path"])))
        if not vault.is_absolute():vault=path.parent/vault
        vault=vault.resolve()
        if not vault.is_dir():raise ValueError("vault_directory_required")
        runtime=None
        if data.get("runtime_path"):
            runtime=Path(os.path.expandvars(os.path.expanduser(data["runtime_path"])))
            if not runtime.is_absolute():runtime=path.parent/runtime
            runtime=runtime.resolve()
            if runtime.is_relative_to(vault):raise ValueError("runtime_must_be_outside_vault")
        from zoneinfo import ZoneInfo
        timezone=data.get("timezone","UTC");ZoneInfo(timezone)
        roots=tuple(data.get("note_roots",[]))
        for name in roots:resolve_member(vault,name+"/placeholder.md")
        categories=data.get("categories",{})
        if not isinstance(categories,dict) or any(not isinstance(v,list) for v in categories.values()):raise ValueError("invalid_categories")
        for prefixes in categories.values():
            for prefix in prefixes:resolve_member(vault,prefix.rstrip("/")+"/placeholder.md")
        cfg=cls(vault,data["ledger_path"],data.get("state_path"),roots,categories,timezone,runtime,data.get("writes_enabled",False) is True)
        resolve_member(vault,cfg.ledger)
        if cfg.state:resolve_member(vault,cfg.state)
        if cfg.writes_enabled and runtime is None:raise ValueError("write_runtime_required")
        return cfg

    def data_file(self,name):
        if name not in {self.ledger,self.state}:raise AccessError("unconfigured_data_file")
        return resolve_member(self.vault,name)

    def note_file(self,name):
        p=resolve_member(self.vault,name)
        if p.suffix.lower()!=".md" or not any(p.is_relative_to(resolve_member(self.vault,r)) for r in self.note_roots):
            raise AccessError("note_scope_denied")
        return p
