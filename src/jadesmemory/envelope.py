import json
import uuid
from jsonschema import Draft202012Validator,FormatChecker
from .common import content_hash,now

NAMESPACE=uuid.uuid5(uuid.NAMESPACE_URL,"urn:jadesmemory:message:v1")
SCHEMA={"type":"object","additionalProperties":False,"required":["source","thread_id","turn_id","message_id","message_key","role","content_hash","captured_at","source_updated_at","blockers","cursor"],
"properties":{**{x:{"type":"string","minLength":1} for x in ("source","thread_id","turn_id","message_id","message_key")},
"role":{"enum":["user","assistant","tool"]},"content_hash":{"type":"string","pattern":"^[0-9a-f]{64}$"},
"captured_at":{"type":"string","format":"date-time"},"source_updated_at":{"type":"number","minimum":0},
"blockers":{"type":"array","uniqueItems":True,"items":{"enum":["missing_image","content_truncated","missing_cursor","needs_more_pages","read_error","reread_required"]}},
"cursor":{"type":["string","null"]}}}
def message_key(source,thread,message,namespace=NAMESPACE):
    return str(uuid.uuid5(namespace,json.dumps([source,thread,message],ensure_ascii=False,separators=(",",":"))))
def make(source,thread,turn,message,text,updated,role="user",blockers=(),cursor=None,namespace=NAMESPACE):
    b=list(blockers)
    if "needs_more_pages" in b and not cursor:b[b.index("needs_more_pages")]="missing_cursor"
    value={"source":source,"thread_id":thread,"turn_id":turn,"message_id":message,"message_key":message_key(source,thread,message,namespace),
           "role":role,"content_hash":content_hash(text),"captured_at":now(),"source_updated_at":updated,"blockers":b,"cursor":cursor}
    validate(value,namespace);return value
def validate(value,namespace=NAMESPACE):
    Draft202012Validator(SCHEMA,format_checker=FormatChecker()).validate(value)
    if value["message_key"]!=message_key(value["source"],value["thread_id"],value["message_id"],namespace):raise ValueError("source_key_mismatch")
    if "needs_more_pages" in value["blockers"] and not value["cursor"]:raise ValueError("continuation_cursor_required")
