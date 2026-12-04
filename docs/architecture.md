# Architecture and boundaries

External source adapters -> Source Envelope -> AI extraction -> deterministic Memory Core -> external Vault. Read-only MemoryView -> official MCP SDK -> local stdio client. Optional Obsidian MCP remains independent.

AI interprets meaning, value, corrections and forgetting intent. Programs validate schemas, references, IDs, hashes, locks and journals. MCP has no write tools or arbitrary-file tool. Config explicitly selects a Vault, ledger, note roots and optional state. Traversal, hidden paths and reparse points are rejected. Runtime must be outside the Vault.

Implemented locally: read projection, bounded lexical queries, synthetic fixtures and experimental single-ledger transactions. Deferred: production publication, checkpoint/remote-receipt binding, platform pagination integrations, full historical backfill and controlled MCP writes. No production migration has occurred.

Upgrade path: pin a verified release, make a private backup, shadow-read existing state, compare results, then separately authorize a tested migration. Rollback retains the previous publisher and data; no automatic upgrade or destructive migration.
