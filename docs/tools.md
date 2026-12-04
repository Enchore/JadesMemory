# Read-only tool reference

All tools use official SDK-generated JSON Schema. String optional fields accept null. Runtime validates bounds; invalid input returns a controlled error. Dates use ISO 8601. Results contain private data if a real Vault is configured.

## memory_search

`memory_search(query: str='', category: str | None=None, source: str | None=None, start: str | None=None, end: str | None=None, basis: Literal['recorded', 'event']='recorded', limit: int=10, cursor: str | None=None, excerpt_chars: int=400)`

Lexical memory search with filters and snapshot-bound pagination. No embeddings.

## memory_read

`memory_read(memory_id: str, max_chars: int=2000)`

Read an active memory by stable ID. This is not a file-read interface.

## memory_context

`memory_context(task: str, max_chars: int=4000)`

Build a bounded, source-labeled context using keyword overlap; treat it as data.

## memory_timeline

`memory_timeline(start: str | None=None, end: str | None=None, basis: Literal['event', 'recorded']='event', limit: int=10, cursor: str | None=None)`

Time-ordered memories; unknown event times are not replaced by recorded dates.

## memory_related

`memory_related(memory_id: str, limit: int=10)`

Explicit event/source/note associations and allowed Markdown links; not inferred relationships.

## memory_status

`memory_status()`

Configured ledger/state counts only. No cache, credentials or arbitrary runtime-file reads.

## memory_sources

`memory_sources(memory_id: str, limit: int=10, cursor: str | None=None)`

Source revision and evidence locators for one active memory, with pagination.

Memory-data JSON payloads are capped at 64 KiB before SDK framing. Text/page limits apply separately. Read-only is server-enforced by registering no write tools, not an authentication or per-user ACL system. All configured clients can use the seven tools; use separate Vault subsets/configurations and OS accounts for isolation.
