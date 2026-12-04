# MCP clients (manual configuration only)

Install into an isolated environment. Set command to that environment's jadesmemory-mcp executable and provide --config plus an external config path. Generic Claude-compatible JSON below uses a project-relative fictional config; set cwd in your client to the candidate project, or replace the argument with your own external config. Do not commit real paths or credentials.

```json
{"mcpServers":{"jadesmemory":{"command":"jadesmemory-mcp","args":["--config","examples/demo-config.json"]}}}
```

Codex TOML shape:

```toml
[mcp_servers.jadesmemory]
command = "jadesmemory-mcp"
args = ["--config", "examples/demo-config.json"]
```

Confirm your client supports stdio and its configuration location. TRAE and other clients need their own verified schema; they have not been tested here. No settings have been installed. Cloud clients may receive returned memories.

Optional Obsidian Connector uses a separate server name and separately approved HTTP endpoint/token. Keep tokens in client-managed environment/secret storage, never literal committed headers. No shared write authority is implied.
