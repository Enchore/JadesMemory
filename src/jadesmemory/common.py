import hashlib
import json
import os
import tempfile
from datetime import datetime, timezone
from pathlib import Path

def now():
    return datetime.now(timezone.utc).isoformat()

def digest(data):
    return hashlib.sha256(data).hexdigest()

def content_hash(text):
    # v1: UTF-8 exact text, no whitespace trimming or Unicode normalization.
    return digest(text.encode("utf-8"))

def encoded(value):
    return (json.dumps(value, ensure_ascii=False, indent=2, sort_keys=True)+"\n").encode("utf-8")

def atomic_bytes(path, data):
    path=Path(path);path.parent.mkdir(parents=True,exist_ok=True)
    fd,tmp=tempfile.mkstemp(prefix=".memory-",dir=path.parent)
    try:
        with os.fdopen(fd,"wb") as f:
            f.write(data);f.flush();os.fsync(f.fileno())
        os.replace(tmp,path)
    finally:
        if os.path.exists(tmp):os.unlink(tmp)

def atomic_json(path,value):
    atomic_bytes(path,encoded(value))

def read_json(path, default=None):
    p=Path(path)
    return json.loads(p.read_text(encoding="utf-8-sig")) if p.exists() else default
