from jsonschema import Draft202012Validator,FormatChecker
from .envelope import validate
MEMORY_SCHEMA={"type":"object","required":["id","status","text","note_path","sources"],"properties":{
"id":{"type":"string","minLength":1,"maxLength":128},"status":{"enum":["active","excluded"]},
"text":{"type":"string","maxLength":1000000},"note_path":{"type":"string","minLength":1},
"assertion_status":{"enum":["user_stated","agent_reported","inferred","unconfirmed"]},
"sources":{"type":"array","minItems":1,"items":{"type":"object","required":["message_key","content_hash"],"properties":{"message_key":{"type":"string"},"content_hash":{"type":"string","pattern":"^[0-9a-f]{64}$"}}}}}}
def validate_record(value):
    Draft202012Validator(MEMORY_SCHEMA,format_checker=FormatChecker()).validate(value)
def validate_ledger(value,config):
    if set(value)!={"schema_version","messages","memories","exclusions"} or value["schema_version"]!=1:raise ValueError("invalid_ledger_schema")
    for key,row in value["messages"].items():
        for e in [row["current"]]+row.get("versions",[]):
            validate(e)
            if e["message_key"]!=key:raise ValueError("message_key_mismatch")
    for key,m in value["memories"].items():
        validate_record(m)
        if m["id"]!=key:raise ValueError("memory_id_mismatch")
        config.note_file(m["note_path"])
        for ref in m["sources"]:
            row=value["messages"].get(ref["message_key"])
            if not row or not any(e["content_hash"]==ref["content_hash"] for e in [row["current"]]+row.get("versions",[])):raise ValueError("missing_source_revision")
